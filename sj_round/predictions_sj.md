# Synthesis-jobs round: predictions (commit before any Job of this round runs)

**Question.** The link's peak memory comes during Vivado's block-level synthesis, when it runs up to 8 synthesis
jobs at once (138 module runs for a U55C link). If the number of parallel synthesis runs
(`v++ --vivado.synth.jobs N`) is reduced, how much does the peak fall, and how much longer does the link take?

**Design of the round.** 13 links, all with the study setup (hls4ml 8912ed2, Vitis 2024.2, U55C, SLR2, 8 CPU / 40 Gi
link Job, no card stage), all pinned to one CPU type (Xeon E5-2697 v3, Fullerton nodes; fallback EPYC 7742 if the
pool is full, recorded in config_link.txt). The only change from earlier links is `--vivado.synth.jobs N`.

| design | N | earlier link on Xeon E5-2697 v3 (default jobs) | earlier peak (GiB) |
|---|---|---|---|
| jet, RF=4, 16-bit, Resource | 1, 2, 4, 8, 16 | 188 min (hls4ml main) | 27.5-30.3 |
| big, RF=4, w8, Resource | 2, 4, 8, 16 | 220 min | 29.4-30.0 |
| wa-cookie, RF=1, 8-bit, Resource (random sample) | 2, 4, 8, 16 | 141 min | 26.2 |

Measured per link (sj_extract.py): most synthesis runs seen at once in the v++ log, link time, synthesis-step time,
peak process memory (cgroup anon) overall and after the synthesis step, peak including page cache, routed WNS.

## Predictions

- **J1 (the option works).** For N <= 8 the largest number of synthesis runs the v++ log reports at once equals N.
  For N = 16 it is above 8.
- **J2 (reproduction).** At N = 8 each design peaks within 10% of its earlier peak (table above).
- **J3 (monotone).** For each design, peak process memory does not increase as N decreases
  (N = 16 >= 8 >= 4 >= 2 >= 1, with 0.5 GiB tolerance).
- **J4 (the useful rule).** At N = 2 every design peaks at or below 20 GiB, so a 24 Gi link Job would have been enough.
- **J5.** At N = 4 every design peaks between 16 and 24 GiB.
- **J6.** At N = 16 every design either peaks at least 20% above its N = 8 peak or is killed for exceeding 40 Gi.
- **J7 (memory after synthesis).** The peak after the synthesis step (placement, routing, bitstream) is within 10% across
  all N for each design, and between 13 and 19 GiB.
- **J8 (time).** Compared with N = 8 on the same CPU type, the link takes 25-100% longer at N = 2,
  0-40% longer at N = 4, and within 10% at N = 16. At N = 1 (jet only) it takes at least 50% longer.
- **J9 (synthesis step).** The synthesis step at N = 2 takes at least 2.5 times as long as at N = 8.
- **J10 (results unchanged).** For each design, every N that completes gives the same routed outcome and the same
  achieved clock; routed WNS differs by at most 0.05 ns across N.

## Scoring

A prediction holds only if it holds for every design it covers. A link that does not finish (OOM, node loss) is
re-run once at the same N; its first attempt is reported. Anything found after looking at the data is labelled post hoc.

## Amendment (before the 12 remaining links were launched)

Both pinned node pools (Xeon E5-2697 v3, EPYC 7742) were full when the first link was submitted, so all links run on
nodes chosen by the scheduler, as in earlier rounds. Peak memory (J2-J7, J10) is compared directly. Link and
synthesis-step times (J8, J9) are compared after dividing by each link's 10 s CPU benchmark (cpu_bench_s.txt), and
also reported raw with the node's CPU type. No prediction threshold was changed.

## Same-node pairs (committed before the pair Jobs ran)

The link-time predictions above (J8, J9) could not be tested with links on different nodes. For each design, the N = 2
and N = 8 links are rerun in one pod (two containers, each 8 CPU / 40 Gi, own cgroup), so both start together on the
same node. Earlier, two copies of one link sharing a node took 1-7% longer than one alone; that applies to both links
of a pair alike.

- **J11 (time cost).** For each design, the N = 2 link takes 10-60% longer than the N = 8 link of the same pair.
- **J12 (synthesis step).** For each design, the synthesis step at N = 2 takes 1.8-3.5 times as long as at N = 8.
- **J13 (reproduction).** Peaks within 10% of this round's earlier links at the same N (N = 2 at or below 20 GiB again),
  and routed WNS identical to the earlier links of the same design.
