#!/bin/sh
# Project 28 session 1 check: awk alone, sharing no code with count1.py. Usage: sh check1.sh TABLE.txt
# Prints: rows, valid by hand, and just-beneath / just-above counts for operator and inspector gravimetric samples before 2016-08-01.
awk -F'|' '
NR == 1 { next }
{
  rows++
  for (i = 1; i <= NF; i++) gsub(/"/, "", $i)
  v = $12; gsub(/ /, "", v)
  if (v != "?" && v != "") next
  c = $6; if (c !~ /^[0-9]*\.?[0-9]+$/) next
  t = $7; gsub(/ /, "", t); if (t == "0" || t == "9") next
  split($3, d, "/"); y = d[3] + 0; m = d[1] + 0; dd = d[2] + 0
  if (y < 1900) next
  h = ($2 == "Y") ? "inspector" : (($2 == "N") ? "operator" : "other")
  valid[h]++
  dev = $29; gsub(/ /, "", dev)
  if (dev == "CPDM") next
  key = y * 10000 + m * 100 + dd
  if (key >= 20160801) next
  e = $26 + 0; if ($26 == "" || e <= 0) next
  r = (c + 0) / e
  if (r > 0.9 && r <= 1.0) beneath[h]++
  else if (r > 1.0 && r <= 1.1) above[h]++
}
END {
  print "rows", rows
  print "valid_operator", valid["operator"] + 0
  print "valid_inspector", valid["inspector"] + 0
  print "operator_G1_beneath", beneath["operator"] + 0
  print "operator_G1_justabove", above["operator"] + 0
  print "inspector_G1_beneath", beneath["inspector"] + 0
  print "inspector_G1_justabove", above["inspector"] + 0
}' "$1"
