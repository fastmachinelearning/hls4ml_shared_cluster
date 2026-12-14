#!/bin/bash
# Same-node pairs: for each design, the N=2 and N=8 links start together in one pod, so link times compare directly.
#   ./launch_sp.sh s1        stage 1 for the 6 links (about 10-40 min, all at once)
#   ./launch_sp.sh pairs     after all 6 stage-1 runs succeeded: the 3 pair Jobs
#   ./launch_sp.sh status    stage 1, pair Jobs and the node each pair landed on
#   ./launch_sp.sh collect   copy results to ./results and print the table (includes the earlier sj links)
set -e
cd "$(dirname "$0")"
SP=$(ls designs | sed 's/\.env$//' | grep '^sp-' | tr '\n' ' ')
case "$1" in
  s1) for d in $SP; do ./launch.sh $d --only s1; done ;;
  pairs)
    for d in $SP; do
      r=$(kubectl logs job/pipe-$d 2>/dev/null | grep -c "s1 succeeded" || true)
      [ "$r" -ge 1 ] || { echo "stage 1 of $d has not succeeded yet; wait (./launch_sp.sh status)"; exit 1; }
    done
    for f in pairs/*.yaml; do kubectl apply -f $f; done ;;
  status)
    for d in $SP; do printf "%-26s %s\n" "$d" "$(kubectl logs job/pipe-$d --tail=1 2>/dev/null | cut -c1-80)"; done
    kubectl get pods -o wide 2>/dev/null | grep -E "^NAME|^sp-.*-pair" || echo "no pair pods yet" ;;
  collect) ./collect.sh ;;
  *) echo "usage: ./launch_sp.sh s1|pairs|status|collect"; exit 1 ;;
esac
