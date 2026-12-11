#!/bin/sh
# Project 28 session 2 check: awk alone, sharing no code with count2.py. Usage: sh check2.sh TABLE.txt
# Era pre (gravimetric, before 2014-08-01): valid, floor (<= 0.10) and zero counts per hand; matched mine-year strata
# (each hand >= 5 valid) by which hand's floor share is higher; voided rows per hand (all devices). Mine ids stay in memory.
awk -F'|' '
NR == 1 { next }
{
  for (i = 1; i <= NF; i++) gsub(/"/, "", $i)
  h = ($2 == "Y") ? "inspector" : (($2 == "N") ? "operator" : "other")
  v = $12; gsub(/ /, "", v)
  if (v != "?" && v != "") { voided[h]++; next }
  c = $6; gsub(/ /, "", c); if (c !~ /^[0-9]*\.?[0-9]+$/) next
  t = $7; gsub(/ /, "", t); if (t == "0" || t == "9") next
  split($3, d, "/"); y = d[3] + 0; m = d[1] + 0; dd = d[2] + 0
  if (y < 1900) next
  dev = $29; gsub(/ /, "", dev); if (dev == "CPDM") next
  if (y * 10000 + m * 100 + dd >= 20140801) next
  n[h]++
  f = ((c + 0) <= 0.1000001) ? 1 : 0
  fl[h] += f
  if ((c + 0) == 0) z[h]++
  k = $17 SUBSEP y
  if (h == "operator") { on[k]++; of[k] += f } else if (h == "inspector") { inn[k]++; inf[k] += f }
}
END {
  print "pre_valid_operator", n["operator"] + 0
  print "pre_valid_inspector", n["inspector"] + 0
  print "pre_floor_operator", fl["operator"] + 0
  print "pre_floor_inspector", fl["inspector"] + 0
  print "pre_zero_operator", z["operator"] + 0
  print "pre_zero_inspector", z["inspector"] + 0
  print "voided_operator", voided["operator"] + 0
  print "voided_inspector", voided["inspector"] + 0
  for (k in on) if (on[k] >= 5 && inn[k] >= 5) {
    a = of[k] / on[k]; b = inf[k] / inn[k]
    if (a > b) oh++; else if (b > a) ih++; else eq++
  }
  print "pre_strata_operator_higher", oh + 0
  print "pre_strata_inspector_higher", ih + 0
  print "pre_strata_equal", eq + 0
}' "$1"
