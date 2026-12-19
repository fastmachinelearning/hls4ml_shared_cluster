"""Fig. 3 of the paper: (a) peak link memory against the number N of parallel Vivado synthesis runs,
(b) link time at N=8 and N=2 for the same-node pairs, split into the synthesis step and the rest of the link. Values from results/sj.csv (synthesis-jobs round).
usage: python3 fig_synth_jobs.py OUTDIR      (needs LaTeX for the Libertine text, like the other paper figures)"""
import os, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage[T1]{fontenc}\usepackage{libertine}\usepackage[libertine]{newtxmath}",
    "font.family": "serif", "font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.linewidth": 0.7, "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.size": 3, "ytick.major.size": 3, "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "pdf.fonttype": 42,
})
peak = {"jet": {1: 16.52, 2: 16.57, 4: 19.52, 8: 29.41},      # GiB, one link per design and N; N=16 reached 40 Gi
        "big": {2: 17.97, 4: 19.69, 8: 29.79},
        "cookie": {2: 15.14, 4: 18.39, 8: 25.73}}
after = (14.97, 18.02)  # memory after the synthesis step, range over all 19 links
sty = {"jet": ("black", "-"), "big": ("#c2410c", (0, (5, 2))), "cookie": ("0.45", (0, (1, 1.4)))}
name = {"jet": "jet", "big": "big", "cookie": "random"}
pairs = [("jet", 8, 17.9, 69.9), ("jet", 2, 59.6, 69.0), ("big", 8, 22.6, 118.1), ("big", 2, 76.3, 116.5),
         ("cookie", 8, 18.9, 72.7), ("cookie", 2, 59.2, 66.0)]  # same-node pairs: (design, N, synthesis min, rest min)
from matplotlib.patches import Patch
fig, (a, b) = plt.subplots(1, 2, figsize=(5.4, 2.05), gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.55))
a.axhspan(*after, color="0.9", lw=0, zorder=0)
a.text(0.0, after[0] - 0.8, "after synthesis", fontsize=7.5, color="0.35", va="top")
for d, v in peak.items():
    c, ls = sty[d]; xs = sorted(v)
    a.plot(np.log2(xs), [v[x] for x in xs], color=c, ls=ls, lw=1.3, zorder=3)
    a.plot([3, 4], [v[8], 40], color=c, lw=0.8, ls=":", zorder=2)
a.axhline(40, color="0.55", lw=0.8)
a.text(0.0, 40.7, r"40\,Gi limit", fontsize=7.5, color="0.35", va="bottom")
a.text(4.15, 40.7, r"killed or stalled", fontsize=7.5, color="0.2", ha="right", va="bottom")
a.set_xticks(range(5)); a.set_xticklabels(["1", "2", "4", "8", "16"]); a.set_xlim(-0.2, 4.2)
a.set_ylim(0, 45); a.set_yticks(range(0, 41, 10))
a.set_xlabel("Parallel synthesis runs $N$"); a.set_ylabel("Peak memory (GiB)")
a.set_title("(a) Memory", fontsize=9, loc="left", pad=3)
a.legend([Line2D([], [], color=sty[d][0], ls=sty[d][1], lw=1.3) for d in peak], ["jet", "big", "random design"],
         loc="upper left", bbox_to_anchor=(0.0, 0.88), frameon=False, fontsize=7.5, handlelength=2.6)
ys = np.array([5.2, 4.4, 3.0, 2.2, 0.8, 0.0])
for y, (d, n, syn, rest) in zip(ys, pairs):
    b.barh(y, syn, height=0.62, color="0.25", lw=0)
    b.barh(y, rest, left=syn, height=0.62, color="0.82", edgecolor="0.25", lw=0.5)
    b.text(syn + rest + 4, y, f"{syn + rest:.0f}", fontsize=7.5, va="center")
b.set_yticks(ys); b.set_yticklabels([rf"{name[d]}, $N$={n}" for d, n, *_ in pairs])
b.tick_params(axis="y", length=0)
b.set_xlim(0, 330); b.set_xticks([0, 100, 200]); b.set_ylim(-0.5, 5.75); b.set_xlabel("Link time (min), same node")
b.set_title("(b) Time", fontsize=9, loc="left", pad=3)
b.legend([Patch(color="0.25"), Patch(facecolor="0.82", edgecolor="0.25", lw=0.5)], ["synthesis", "rest of link"],
         loc="lower right", frameon=False, fontsize=7.5, handlelength=1.2)
fig.savefig(f"{OUT}/fig_synth_jobs.pdf"); print("ok", OUT)
