#!/bin/sh
# Project 28 session 3 check: awk and sort alone, sharing no code with build3.py. Usage: sh check3.sh TABLE.txt YEAR...
# For each year: per hand, same job (sample type 1; the operator on its device with the most type-1 samples that year) and
# everything (all valid samples): n and floor (<= 0.10) counts; same job: the median disc, value at 0-based index
# floor(0.505 * n) of the sorted concentrations. Prints one line per figure.
T="$1"; shift
for Y in "$@"; do
  awk -F'|' -v Y="$Y" '
  NR == 1 { next }
  {
    for (i = 1; i <= NF; i++) gsub(/"/, "", $i)
    v = $12; gsub(/ /, "", v); if (v != "?" && v != "") next
    c = $6; gsub(/ /, "", c); if (c !~ /^[0-9]*\.?[0-9]+$/) next
    t = $7; gsub(/ /, "", t); if (t == "0" || t == "9") next
    split($3, d, "/"); y = substr(d[3], 1, 4) + 0; if (y != Y) next
    h = ($2 == "Y") ? "inspector" : (($2 == "N") ? "operator" : ""); if (h == "") next
    dev = $29; gsub(/ /, "", dev); dev = (dev == "CPDM") ? "monitor" : "filter"
    f = ((c + 0) <= 0.1000001) ? 1 : 0
    en[h]++; ef[h] += f
    if (t == "1") { sn[h, dev]++; sf[h, dev] += f; print h, dev, c > "/dev/stderr" }
  }
  END {
    od = (sn["operator", "monitor"] > sn["operator", "filter"]) ? "monitor" : "filter"
    print Y, "same", "operator", "device", od
    print Y, "same", "operator", "n", sn["operator", od] + 0
    print Y, "same", "operator", "floor", sf["operator", od] + 0
    print Y, "same", "inspector", "n", sn["inspector", "filter"] + sn["inspector", "monitor"]
    print Y, "same", "inspector", "floor", sf["inspector", "filter"] + sf["inspector", "monitor"]
    print Y, "everything", "operator", "n", en["operator"] + 0
    print Y, "everything", "operator", "floor", ef["operator"] + 0
    print Y, "everything", "inspector", "n", en["inspector"] + 0
    print Y, "everything", "inspector", "floor", ef["inspector"] + 0
  }' "$T" 2> /tmp/check3_$Y.txt > /tmp/check3_$Y.out
  cat /tmp/check3_$Y.out
  OD=$(awk '$4 == "device" { print $5 }' /tmp/check3_$Y.out)
  for H in operator inspector; do
    if [ "$H" = operator ]; then awk -v D="$OD" '$1 == "operator" && $2 == D { print $3 }' /tmp/check3_$Y.txt > /tmp/check3_v.txt
    else awk '$1 == "inspector" { print $3 }' /tmp/check3_$Y.txt > /tmp/check3_v.txt; fi
    N=$(wc -l < /tmp/check3_v.txt)
    K=$(awk -v n="$N" 'BEGIN { printf "%d", int(0.505 * n) + 1 }')
    M=$(sort -g /tmp/check3_v.txt | sed -n "${K}p")
    echo "$Y same $H median $M"
  done
  rm -f /tmp/check3_$Y.txt /tmp/check3_$Y.out /tmp/check3_v.txt
done
