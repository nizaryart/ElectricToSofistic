#!/bin/bash
# Copies the Qucs-S schematics and models into qucs/ so that Git saves them. Run it before a commit.
# "bash tools/qucs_sync.sh restore" copies them back to the Qucs-S workspace (it overwrites the files there).
P=/mnt/c/Users/pc/QucsWorkspace/Synth_prj; Q="$(dirname "$0")/../qucs"; mkdir -p "$Q"
if [ "$1" = restore ]; then mkdir -p "$P"; cp -v "$Q"/*.sch "$Q"/*.lib "$P"/; else cp "$P"/*.sch "$P"/*.lib "$Q"/ && ls "$Q"; fi
