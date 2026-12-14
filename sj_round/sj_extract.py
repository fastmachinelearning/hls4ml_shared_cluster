"""Per link of the synthesis-jobs round: requested and observed parallel synthesis runs, link time, synthesis-step time,
peak process memory overall and after synthesis (placement/routing), peak including page cache, routed WNS.
usage: python3 sj_extract.py RESULTS_DIR > sj.csv"""
import csv, datetime, glob, os, re, sys
R = sys.argv[1]
def at(day, hms):
    h, m, s = map(int, hms.split(":"))
    return datetime.datetime(day.year, day.month, day.day, h, m, s, tzinfo=datetime.timezone.utc).timestamp()
w = csv.writer(sys.stdout)
w.writerow(["design", "jobs_requested", "jobs_max_seen", "outcome", "node", "cpu_bench_s", "link_min", "synth_step_min",
            "peak_anon_gib", "peak_anon_after_synth_gib", "peak_incl_cache_gib", "wns_ns"])
for d in sorted(glob.glob(os.path.join(R, "*"))):
    if not os.path.isdir(d) or not os.path.exists(os.path.join(d, "mem_link.csv")): continue
    n = os.path.basename(d)
    rd = lambda f, dflt="": open(os.path.join(d, f)).read().strip() if os.path.exists(os.path.join(d, f)) else dflt
    cfg = rd("config_link.txt")
    jobs = re.search(r"SYNTH_JOBS=(\d+)", cfg); node = re.search(r"NODE_NAME=(\S+)", cfg)
    rows = list(csv.DictReader(open(os.path.join(d, "mem_link.csv"))))
    rows = [r for r in rows if r["mem_anon_bytes"] not in ("", "NA")]
    link = [r for r in rows if r["stage"] == "link"]
    t0 = int(link[0]["unix_time"]) if link else None
    t1 = int(link[-1]["unix_time"]) if link else None
    G = 2**30
    s_end = None
    log = rd("vpp_link.log")
    if log and t0:
        day = datetime.datetime.fromtimestamp(t0, datetime.timezone.utc).date()
        a = re.search(r"\[(\d\d:\d\d:\d\d)\] Run vpl: Step synth: Started", log)
        b = re.search(r"\[(\d\d:\d\d:\d\d)\] Run vpl: Step synth: Completed", log)
        if a and b:
            s_start, s_end = at(day, a.group(1)), at(day, b.group(1))
            if s_end < s_start: s_end += 86400
    post = [int(r["mem_anon_bytes"]) for r in link if s_end and int(r["unix_time"]) > s_end]
    wns = re.search(r"WNS\(ns\).*?\n[\s-]+\n\s*(-?\d+\.\d+)", " ".join(open(f).read() for f in glob.glob(os.path.join(d, "*timing_summary*routed*.rpt"))), re.S)
    w.writerow([n, jobs.group(1) if jobs else "", rd("synth_jobs_max.txt"), rd("link_outcome.txt", "none"),
                node.group(1) if node else "", rd("cpu_bench_s.txt"),
                round((t1 - t0) / 60, 1) if t0 else "",
                round((s_end - s_start) / 60, 1) if s_end else "",
                round(max(int(r["mem_anon_bytes"]) for r in link) / G, 2) if link else "",
                round(max(post) / G, 2) if post else "",
                round(max(int(r["mem_current_bytes"]) for r in link) / G, 2) if link else "",
                wns.group(1) if wns else ""])
