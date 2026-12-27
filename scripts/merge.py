"""Add MapAtlas cameras that OpenStreetMap doesn't have. Unconfirmed ones are marked possible."""
import json,math,collections as C
D=lambda a,b:math.hypot((a[0]-b[0])*111195,(a[1]-b[1])*111195*math.cos(math.radians(a[0])))
class Grid:
    def __init__(s,P):
        s.g=C.defaultdict(list)
        for p in P:s.g[int(p[0]*200),int(p[1]*200)].append(p)
    def near(s,p):
        i,j=int(p[0]*200),int(p[1]*200);return min((D(p,q) for a in(-1,0,1) for b in(-1,0,1) for q in s.g[i+a,j+b]),default=9e9)
P=lambda c:(c['lat'],c['lon'])
base=json.load(open('work/cameras.json'));O=Grid([P(c) for c in base if c['id']<10**13])
src=json.load(open('sources/mapatlas-gb.json'))['cameras'];new=[]
def add(c):
    c={k:v for k,v in c.items() if v}
    for o in new:
        if abs(o['lat']-c['lat'])<.0005 and D(P(o),P(c))<40 and o.get('red')==c.get('red'):
            # Same spot listed twice: keep one, and warn from every direction if they differ.
            a,b=o.get('axis'),c.get('axis')
            if a is None or b is None or min(abs(a-b)%180,180-abs(a-b)%180)>30:o.pop('axis',None)
            if o.get('limit')!=c.get('limit'):o.pop('limit',None)
            if not c.get('possible'):o.pop('possible',None)
            return
    new.append(c)
for red in(False,True):
    S=Grid([P(c) for c in new])
    for m in src:
        if (m['class']=='signal')!=red or O.near(P(m))<100 or red and S.near(P(m))<60:continue
        add({'lat':round(m['lat'],6),'lon':round(m['lon'],6),'axis':m.get('axis'),'limit':m.get('limit'),'average':m['class']=='corridor',
             'red':red,'alsoSpeed':m.get('alsoSpeed'),'possible':not m.get('confirmed')})
for i,c in enumerate(new):c['id']=2*10**13+i
json.dump(sorted(base+new,key=lambda c:c['lat']),open('work/merged.json','w'))
print(len(base),'+',len(new))
