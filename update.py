"""Rebuild cameras-uk.json from OpenStreetMap. Publishes nothing if the result looks wrong."""
import datetime,hashlib,json,os,subprocess,sys,time,urllib.parse,urllib.request
AREA='area["ISO3166-1"="GB"]["admin_level"="2"]->.a;'
QUERIES={'osm':'[out:json][timeout:170];'+AREA+'node(area.a)["highway"="speed_camera"]->.c;rel(area.a)["type"="enforcement"]["enforcement"~"maxspeed|average_speed"]->.r;(.c;.r;node(r.r););out body;',
 'zones-raw':'[out:json][timeout:170];'+AREA+'rel(area.a)["type"="enforcement"]["enforcement"="average_speed"];out geom;'}
SERVERS=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
def fetch(name):
    for attempt in range(6):
        try:
            r=urllib.request.Request(SERVERS[attempt%2],urllib.parse.urlencode({'data':QUERIES[name]}).encode(),{'User-Agent':'campo/1.0'})
            d=json.load(urllib.request.urlopen(r,timeout=200))
            # A server that ran out of time answers with a partial list and a remark.
            if d.get('remark') or not d['elements']:raise ValueError(d.get('remark','empty'))
            json.dump(d,open(f'work/{name}.json','w'));print(name,len(d['elements']));return
        except Exception as e:print(name,'attempt',attempt+1,'failed:',e);time.sleep(20*(attempt+1))
    sys.exit('OpenStreetMap could not be reached. The last good list stays.')
def problems(new,old):
    P=[];c,z=new['cameras'],new['zones'];osm=lambda l:sum(x['id']<10**13 for x in l['cameras'])
    if len(c)<5000:P.append(f'only {len(c)} cameras')
    if len(z)<50:P.append(f'only {len(z)} zones')
    if len({x['id'] for x in c})!=len(c):P.append('repeated ids')
    if any(not(49<x['lat']<61.5 and -9<x['lon']<2.5) for x in c):P.append('a camera outside the UK')
    if any(x.get('limit') not in(None,10,20,30,40,50,60,70) for x in c+z):P.append('an impossible limit')
    if any(len(l)<2 for x in z for l in x['lines']):P.append('a broken zone')
    if old:
        for n,a,b in(('OpenStreetMap cameras',osm(old),osm(new)),('zones',len(old['zones']),len(z)),('cameras',len(old['cameras']),len(c))):
            if b<.93*a or b>1.25*a:P.append(f'{n} went from {a} to {b}')
    return P
def main():
    os.makedirs('work',exist_ok=True)
    if '--offline' not in sys.argv:
        for q in QUERIES:fetch(q)
    for s in('make_cameras','make_zones','merge'):subprocess.run([sys.executable,f'scripts/{s}.py'],check=True)
    old=json.load(open('cameras-uk.json')) if os.path.exists('cameras-uk.json') else None
    new={'schema':1,'updated':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'),'cameras':json.load(open('work/merged.json')),'zones':json.load(open('work/zones.json'))}
    bad=problems(new,old)
    if bad and '--force' not in sys.argv:sys.exit('Not published: '+'; '.join(bad))
    data=json.dumps(new,separators=(',',':')).encode();open('cameras-uk.json','wb').write(data)
    json.dump({'schema':1,'updated':new['updated'],'sha256':hashlib.sha256(data).hexdigest(),'cameras':len(new['cameras']),'zones':len(new['zones'])},open('version.json','w'),indent=1)
    print('Ready:',len(new['cameras']),'cameras,',len(new['zones']),'zones')
if __name__=='__main__':main()
