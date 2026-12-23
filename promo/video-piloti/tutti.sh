#!/bin/bash
# tutte le scene (o quelle passate: "pilota n"), due alla volta
cd "$(dirname "$0")"; rm -f fine.txt
(if [ $# -gt 0 ]; then printf '%s\n' "$@"; else for i in 0 1 2 3 4; do for p in skenderbeu qemali jovanbregu ollga boletini; do echo $p $i; done; done; fi) | xargs -P 2 -L1 sh -c 'timeout 900 python3 gira.py $0 --scene $1 2>&1 | cut -c1-70 | tail -2 >> fine.txt'; echo FINE >> fine.txt
