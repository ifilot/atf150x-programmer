#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p work stl renders
for part in base lid marks leonardo shield body band inlays; do
    case "$part" in
        base|lid) dir=stl;;
        *) dir=work;;
    esac
    openscad --hardwarnings -D "part=\"$part\"" -o "$dir/$part.stl" programmer.scad
done
