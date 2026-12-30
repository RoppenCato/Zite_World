#!/bin/sh
# go.sh 04 [m|f] [cell]: made for a trial and seen from six sides, large, and at the size of 8 m
cd "/c/dev/Zite World/Art Director"; export PYTHONDONTWRITEBYTECODE=1
STAT=$S LIMIT=600 python tools/zite/bl.py tools/zite/make/made_m/run.py $1 mf try | grep -v WROTE && python tools/zite/make/made_m/see.py turn $1 work/made_m/a.png ${2:-m} try cell=${3:-420x560} | grep -v SHEET
true
