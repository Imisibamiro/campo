"""Turn the OpenStreetMap download into the app's compact camera list."""
import json,math,re,collections
els=json.load(open('work/osm.json'))['elements']
nodes={e['id']:e for e in els if e['type']=='node'}
def limit(t):
    m=re.fullmatch(r'(\d+)\s*(mph)?',(t.get('maxspeed') or t.get('enforcement:maxspeed') or '').strip())
    return int(m[1]) if m and int(m[1]) in(10,20,30,40,50,60,70) else None
def bearing(a,b):
    p,q=math.radians(a['lat']),math.radians(b['lat']);d=math.radians(b['lon']-a['lon'])
    return round(math.degrees(math.atan2(math.sin(d)*math.cos(q),math.cos(p)*math.sin(q)-math.sin(p)*math.cos(q)*math.cos(d)))%360)
def dist(a,b): return math.hypot((a['lat']-b['lat'])*111195,(a['lon']-b['lon'])*111195*math.cos(math.radians(a['lat'])))
rels=collections.defaultdict(list)
for r in els:
    if r['type']=='relation':
        for m in r['members']:
            if m['role']=='device' and m['type']=='node': rels[m['ref']].append(r)
CP={c:i*22.5 for i,c in enumerate('N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW'.split())}
out=[];skip=0
for i,n in nodes.items():
    t=n.get('tags',{})
    if t.get('highway')!='speed_camera' and i not in rels: continue
    if t.get('active')=='no' or t.get('closed')=='yes' or t.get('disused')=='yes': skip+=1;continue
    travel=[];known=bool(rels[i]);l=limit(t);avg='average' in str(t.get('enforcement',''))
    for r in rels[i]:
        g=lambda role:[nodes[m['ref']] for m in r['members'] if m['role']==role and m['type']=='node' and m['ref'] in nodes]
        f,o=g('from'),g('to')
        a=r['tags']['enforcement']=='average_speed'; avg=avg or a
        l=l or limit(r['tags'])
        # Travel direction is only trusted for short, unambiguous from->to pairs.
        if len(f)==1 and len(o)==1 and not a and 15<dist(f[0],o[0])<1500: travel.append(bearing(f[0],o[0]))
        else: known=False
    c={'id':i,'lat':round(n['lat'],6),'lon':round(n['lon'],6)}
    if l: c['limit']=l
    if avg: c['average']=True
    if known and travel: c['travel']=travel
    elif t.get('direction'):
        # Mappers disagree on which way "direction" points, so keep only the road's axis.
        d=t['direction'];x=CP.get(d)
        if x is None and re.fullmatch(r'\d+(\.\d+)?',d): x=float(d)
        if x is not None: c['axis']=round(x)%360
    out.append(c)
out.sort(key=lambda c:c['lat'])
json.dump(out,open('work/cameras.json','w'),separators=(',',':'))
print(len(out),'cameras, skipped',skip,'|limit',sum('limit' in c for c in out),'travel',sum('travel' in c for c in out),'axis',sum('axis' in c for c in out),'average',sum('average' in c for c in out))
