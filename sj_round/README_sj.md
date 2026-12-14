# Synthesis-jobs round

The same U55C link with Vivado allowed 1, 2, 4, 8 or 16 parallel synthesis runs (`v++ --vivado.synth.jobs N`), to measure
how peak memory and link time trade off. 13 links on one CPU type. Predictions: `predictions_sj.md`.

Run from this folder, with your namespace as the current kubectl context:

    ./launch_sj.sh smoke                 # jet at N=2: stage 1 (about 10 min) then the link
    ./launch_sj.sh check                 # about 15 min into the link: must say "...at once so far: 2"
    ./launch_sj.sh all                   # the other 12 links (start after check passes)
    ./launch_sj.sh status                # one line per design
    ./launch_sj.sh collect               # results/ and the table (results/sj.csv)

If links stay Pending for more than an hour: `POOL_NAME=epyc7742 ./launch_sj.sh all` (only for designs not yet started).
Changes from batch 2: `job-s2-TEMPLATE.yaml` (node pool, `--vivado.synth.jobs`, records the runs seen at once and the
synthesis-step times), `launch.sh` (JOBS and POOL), `sj_extract.py` (the table). Stage 1 and the controller are unchanged.
