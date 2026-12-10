#!/bin/bash
# Run from this folder: opens the 8 PRs on CyberTimon/RapidRAW from freeknet branches.
set -e
declare -A B=([l4]=fix/474-remember-import-settings [l5]=fix/1955-delete-grouped-files [m5]=fix/1241-export-time-tags [m4]=fix/2204-reread-exif [m3]=fix/517-in-camera-ratings [n1]=fix/1689-lens-matching [p3]=perf/crop-preview-latest-wins [n3]=fix/1480-centre-keys)
for id in l4 l5 m5 m4 m3 n1 p3 n3; do
  gh pr create --repo CyberTimon/RapidRAW --base main --head "freeknet:${B[$id]}" --title "$(cat $id.title)" --body-file "$id.md"
done
