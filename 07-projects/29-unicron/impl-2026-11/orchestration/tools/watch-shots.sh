#!/usr/bin/env bash
# Exit when at least N new finished screenshots exist under shots/built that were not yet sent.
# usage: watch-shots.sh <N> [max-seconds]
SP=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad
N=${1:-8}; MAX=${2:-5400}; SENT=$SP/shots/sent/list.txt; touch "$SENT"
start=$(date +%s)
while :; do
  new=$(find $SP/shots/built -name '*.png' -mmin +2 2>/dev/null | sort | comm -23 - <(sort "$SENT") | wc -l)
  if [ "$new" -ge "$N" ]; then echo "NEW=$new"; find $SP/shots/built -name '*.png' -mmin +2 | sort | comm -23 - <(sort "$SENT"); exit 0; fi
  [ $(( $(date +%s) - start )) -ge "$MAX" ] && { echo "TIMEOUT NEW=$new"; exit 0; }
  sleep 60
done
