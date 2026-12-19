# Synthesis-jobs round: scorecard (Dec 14 2026)

13 links, `v++ --vivado.synth.jobs N`, study setup, 8 CPU / 40 Gi, nodes chosen by the scheduler (amendment:
both pinned pools were full). Smoke link (jet N=2) counts as observed for J1.

| design | N | runs seen at once | outcome | link min | synth step min | peak GiB | after synth GiB | incl. cache GiB | WNS ns | CPU bench s |
|---|---|---|---|---|---|---|---|---|---|---|
| jet | 1 | 1 | built | 278.1 | 154.1 | 16.52 | 16.52 | 18.70 | 0.003 | 6.06 |
| jet | 2 | 2 | built | 162.7 | 72.4 | 16.57 | 16.57 | 20.02 | 0.003 | 4.00 |
| jet | 4 | 4 | built | 72.3 | 21.2 | 19.52 | 16.36 | 22.06 | 0.003 | 1.65 |
| jet | 8 | 8 | built | 177.2 | 39.5 | 29.41 | 16.61 | 32.08 | 0.003 | 5.34 |
| jet | 16 | 16 (live log) | hung: 0/138 synthesis runs done after 8.5 h; deleted | - | - | 39.8 | - | 40.0 | - | 4.95 |
| big | 2 | 2 | built | 191.0 | 66.0 | 17.97 | 17.97 | 21.48 | -0.069 | 3.33 |
| big | 4 | 4 | built | 159.8 | 33.7 | 19.69 | 18.02 | 22.51 | -0.069 | 3.94 |
| big | 8 | 8 | built | 395.5 | 51.9 | 29.79 | 18.00 | 32.83 | -0.069 | 14.33 |
| big | 16 | - | OOMKilled after 15.5 min | - | - | 39.8 | - | 40.0 | - | 9.11 |
| cookie | 2 | 2 | built | 194.7 | 76.8 | 15.14 | 15.14 | 17.89 | 0.000 | 5.48 |
| cookie | 4 | 4 | built | 69.3 | 21.2 | 18.39 | 15.15 | 19.57 | 0.000 | 1.65 |
| cookie | 8 | 8 | built | 145.4 | 35.4 | 25.73 | 15.03 | 26.88 | 0.000 | 5.65 |
| cookie | 16 | 16 (live log) | OOMKilled after 52.2 min | - | - | 39.84 | - | 40.0 | - | 2.41 |

## Verdicts

- **J1 held** for every N: 1 (log: "1 job running" 257 times, never more), 2, 4, 8 exact; 16 reached 16 in the live logs.
- **J2 held.** N = 8 peaks 29.41 / 29.79 / 25.73 GiB vs earlier 27.5-30.3 / 29.4-30.0 / 26.2.
- **J3 held** for all three designs (16 > 8 > 4 > 2 >= 1).
- **J4 held.** N = 2 peaks 15.1-18.0 GiB, all <= 20 GiB (including page cache 17.9-21.5 GiB).
- **J5 held.** N = 4 peaks 18.4-19.7 GiB.
- **J6 held.** Two N = 16 links OOMKilled; jet N = 16 reached 39.8 GiB (1.35x its N = 8 peak) and then hung.
- **J7 held.** After-synthesis peak 16.4-16.6 (jet), 18.0 (big), 15.0-15.2 (cookie) GiB, within 2% across N.
- **J8 failed / not testable as planned.** With unpinned nodes, dividing link time by the single-thread benchmark does
  not remove the node effect (the fastest-benchmark node gave the longest normalized times). Normalized N=2 vs N=8:
  jet +23%, big +108%, cookie +38%; N=4: jet +32%, big +47%, cookie +63%; N=1 jet +38%. Reported as failed.
- **J9 mixed.** Normalized synthesis step N=2 / N=8: jet 2.45, big 5.5, cookie 2.24 (threshold 2.5): failed for 2 of 3.
- **J10 held.** Routed WNS identical across N for every design (0.003, -0.069, 0.000 ns).

## Post hoc
- Synthesis took 13-24% of the link at N = 8 and 35-44% at N = 2 (same link, so node speed cancels).
- At N = 16 one link hung instead of failing: the cgroup OOM killer killed synthesis processes, v++ kept waiting.
  A link time limit is what stops this case.
- Raw synthesis step at N = 2 was 66-77 min against 35-52 min at N = 8 (different nodes).

## Same-node pairs (Dec 14 2026)

| design | node | N | link min | synth step min | rest of link min | peak GiB | after synth GiB | incl. cache GiB | WNS ns |
|---|---|---|---|---|---|---|---|---|---|
| jet | exp-19-12 | 2 | 128.6 | 59.6 | 69.0 | 16.51 | 16.51 | 18.72 | 0.003 |
| jet | exp-19-12 | 8 | 87.8 | 17.9 | 69.9 | 29.19 | 16.53 | 30.89 | 0.003 |
| big | node-2-8 | 2 | 192.8 | 76.3 | 116.5 | 17.94 | 17.94 | 20.85 | -0.069 |
| big | node-2-8 | 8 | 140.7 | 22.6 | 118.1 | 30.29 | 17.96 | 32.32 | -0.069 |
| cookie | exp-19-11 | 2 | 125.2 | 59.2 | 66.0 | 15.14 | 15.14 | 17.42 | 0.000 |
| cookie | exp-19-11 | 8 | 91.6 | 18.9 | 72.7 | 26.67 | 14.97 | 28.78 | 0.000 |

- **J11 held.** N=2 took 46% (jet), 37% (big) and 37% (cookie) longer than N=8 on the same node (+41, +52, +34 min).
- **J12 held.** Synthesis step N=2 / N=8: 3.33 (jet), 3.38 (big), 3.13 (cookie).
- **J13 held.** Peaks within 4% of the earlier links at the same N; WNS identical.

Post hoc: the added time is all in the synthesis step; the rest of the link changed by -7 to +1 min.
Charged link cost at N=2 with a 24 Gi request vs N=8 with 40 Gi (same 8 CPU): memory-hours -12% (jet), -18% (big),
-18% (cookie); core-hours +37 to +46%.

CPU use (sj_cpu.csv, cgroup cpu_usage over the link): N=2 links used 2.0-2.6 of 8 cores on average (5-min peaks 4.0-5.5);
N=8 links 2.6-3.9 on average, 5.7-7.5 during the synthesis step. A 4 CPU request at N=2 is plausible but untested.
