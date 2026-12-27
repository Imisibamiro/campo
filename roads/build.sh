#!/bin/bash
# Builds the UK road map Campo uses for speed limits: only roads a car can use, as Valhalla tiles.
# Usage: roads/build.sh <OpenStreetMap extract .osm.pbf> <output folder>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); src=$1; out=$2; mkdir -p "$out/tiles"
osmium tags-filter --overwrite -o "$out/lean.osm.pbf" "$src" \
  w/highway=motorway,motorway_link,trunk,trunk_link,primary,primary_link,secondary,secondary_link,tertiary,tertiary_link,unclassified,residential,living_street
python3 - "$out" <<'P'
import json, subprocess, sys, os
out = os.path.abspath(sys.argv[1])
c = json.loads(subprocess.run([sys.executable, "-m", "valhalla.valhalla_build_config"], capture_output=True, text=True, check=True).stdout)
m = c["mjolnir"]
m.update(tile_dir=out + "/tiles", tile_extract="", admin="", timezone="", traffic_extract="", concurrency=os.cpu_count(),
         include_pedestrian=False, include_bicycle=False, include_driveways=False)
json.dump(c, open(out + "/valhalla.json", "w"), indent=1)
P
bin=$(python3 -c "import valhalla,os;print(os.path.join(os.path.dirname(valhalla.__file__),'bin'))")
"$bin/valhalla_build_tiles" -c "$out/valhalla.json" "$out/lean.osm.pbf" > "$out/build.log" 2>&1 || { tail -30 "$out/build.log"; exit 1; }
python3 "$here/check.py" "$out" ${3:-}
(cd "$out/tiles" && tar --format ustar -cf ../roads.tar [0-9]*)
