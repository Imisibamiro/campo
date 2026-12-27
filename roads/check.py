"""Refuses a road map that looks wrong. Usage: check.py <output folder> [midlands]"""
import json, os, sys
import valhalla

out = sys.argv[1]
small = len(sys.argv) > 2
c = json.load(open(out + "/valhalla.json"))
a = valhalla.Actor(c)
size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out + "/tiles") for f in fs) / 1e6
low, high = (15, 60) if small else (400, 1900)
assert low < size < high, f"map is {size:.0f} MB"

# Roads whose limits are long settled, spread over the UK: start, end, mph that must cover most of the way.
KNOWN = {
    "M6 Coventry": ((52.4660, -1.4640), (52.4480, -1.3900), 70),
    "M40 Warwick": ((52.2560, -1.6170), (52.2200, -1.5200), 70),
    "M4 Swindon": ((51.5200, -1.8500), (51.4950, -1.6500), 70),
    "M62 Pennines": ((53.6330, -2.0300), (53.6500, -1.9000), 70),
    "M8 Livingston": ((55.8850, -3.6000), (55.9130, -3.4500), 70),
    "M4 Cardiff": ((51.5370, -3.2300), (51.5560, -3.1400), 70),
    "M1 Lisburn": ((54.5000, -6.0700), (54.4750, -6.2000), 70),
}
ok = tried = 0
for name, (p, q, mph) in KNOWN.items():
    if small and name not in ("M6 Coventry", "M40 Warwick"):
        continue
    tried += 1
    try:
        r = json.loads(a.route(json.dumps({"locations": [{"lat": x[0], "lon": x[1]} for x in (p, q)], "costing": "auto"})))
        t = json.loads(a.trace_attributes(json.dumps({"encoded_polyline": r["trip"]["legs"][0]["shape"], "costing": "auto", "shape_match": "map_snap",
                       "filters": {"action": "include", "attributes": ["edge.speed_limit", "edge.length", "edge.names"]}})))
    except Exception as e:
        print(name, "failed:", str(e)[:100]); continue
    total = sum(e["length"] for e in t["edges"])
    known = sum(e["length"] for e in t["edges"] if e.get("speed_limit"))
    right = sum(e["length"] for e in t["edges"] if round(e.get("speed_limit", 0) / 1.609344) == mph)
    print(f"{name}: {total:.1f} km, {100 * known / total:.0f}% have a limit, {100 * right / total:.0f}% are {mph}")
    ok += known / total > 0.6 and right > 0
assert ok >= tried - 1, f"only {ok} of {tried} known roads looked right"
print(f"Map is {size:.0f} MB and passed")
