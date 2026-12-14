#!/bin/bash
# Synthesis-jobs round: the same link with Vivado allowed 1, 2, 4, 8 or 16 parallel synthesis runs.
# Run on your Mac from this folder, with your namespace as the current kubectl context.
#   ./launch_sj.sh smoke          one design (jet, 2 jobs): stage 1 + link
#   ./launch_sj.sh check DESIGN   while its link runs: how many synthesis runs Vivado started at once (must equal JOBS)
#   ./launch_sj.sh all            the other 12 links
#   ./launch_sj.sh status         one line per design
#   ./launch_sj.sh collect        copy results to ./results and print the table
# All links run on one CPU type (POOL below). If they stay Pending for over an hour, use the second pool:
#   POOL_NAME=epyc7742 ./launch_sj.sh all
set -e
cd "$(dirname "$0")"
case "${POOL_NAME:-any}" in
  any) POOL="any" ;;
  xeon2697v3) POOL="nautilus-it-cpu03.fullerton.edu, nautilus-it-cpu04.fullerton.edu, nautilus-it-cpu05.fullerton.edu, nautilus-it-cpu06.fullerton.edu, nautilus-it-cpu07.fullerton.edu, nautilus-it-cpu11.fullerton.edu, nautilus-it-cpu12.fullerton.edu" ;;
  epyc7742)   POOL="node-2-2.sdsc.optiputer.net, node-2-6.sdsc.optiputer.net, node-2-7.sdsc.optiputer.net, node-2-8.sdsc.optiputer.net" ;;
  *) echo "POOL_NAME must be xeon2697v3 or epyc7742"; exit 1 ;;
esac
export POOL
SMOKE="sj-jet-r4-p16-res-j2"
ALL=$(ls designs | sed 's/\.env$//' | grep -v "^$SMOKE$" | tr '\n' ' ')
launch() { sed -i.bak '/^POOL=/d' designs/$1.env && rm -f designs/$1.env.bak && echo "POOL=\"$POOL\"" >> designs/$1.env && ./launch.sh $1; }
case "$1" in
  smoke) launch $SMOKE ;;
  all) for d in $ALL; do launch $d; done ;;
  check)
    d=${2:-$SMOKE}
    m=$(kubectl logs job/$d-s2 2>/dev/null | grep -o '[0-9]* jobs running' | awk '{print $1}' | sort -n | tail -1)
    if [ -n "$m" ]; then echo "$d: requested $(grep ^JOBS= designs/$d.env | cut -d= -f2), most synthesis runs seen at once so far: $m"
    else echo "$d: link has not reached synthesis yet (or the link pod is gone)"; fi ;;
  status)
    for d in $SMOKE $ALL; do
      j=$(kubectl get jobs -l design=$d --no-headers 2>/dev/null | awk '{print $1":"$2}' | tr '\n' ' ')
      last=$(kubectl logs job/pipe-$d --tail=1 2>/dev/null | cut -c1-80)
      printf "%-28s %-46s %s\n" "$d" "${j:-not started}" "$last"
    done ;;
  collect) ./collect.sh ;;
  *) echo "usage: ./launch_sj.sh smoke|check [DESIGN]|all|status|collect"; exit 1 ;;
esac
