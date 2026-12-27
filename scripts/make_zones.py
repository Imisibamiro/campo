"""Turn mapped average speed zones into work/zones.json, and add a start warning where no start camera is mapped."""
import json,math,re
R=json.load(open('work/zones-raw.json'))['elements'];cams=[c for c in json.load(open('work/cameras.json')) if c['id']<10**13]
D=lambda a,b:math.hypot((a[0]-b[0])*111195,(a[1]-b[1])*111195*math.cos(math.radians(a[0])))
def bearing(a,b):return round(math.degrees(math.atan2((b[1]-a[1])*math.cos(math.radians(a[0])),b[0]-a[0]))%360)
ln=lambda p:sum(D(a,b) for a,b in zip(p,p[1:]))
def limit(s):
    m=re.fullmatch(r'(\d+)\s*(mph)?',(s or '').strip());return int(m[1]) if m and int(m[1]) in(20,30,40,50,60,70) else None
def smooth(p,w):
    """False if carrying on from p into w would be a U-turn."""
    d=abs(bearing(p[-2],p[-1])-bearing(w[0],w[1]))%360;return min(d,360-d)<140
def chain(ways,start=None):
    """Join road pieces end to end. Returns separate paths where they don't meet."""
    ways=[[q for i,q in enumerate(w) if i==0 or q!=w[i-1]] for w in ways];ways=[w for w in ways if len(w)>1];out=[]
    while ways:
        if start and not out:
            i,rev=min(((i,r) for i in range(len(ways)) for r in(0,1)),key=lambda k:D(ways[k[0]][-1 if k[1] else 0],start))
            p=ways.pop(i);p=p[::-1] if rev else p
        else:p=ways.pop(0)
        go=True
        while go:
            go=False
            for i,w in enumerate(ways):
                if D(p[-1],w[0])<12 and smooth(p,w):p+=w[1:]
                elif D(p[-1],w[-1])<12 and smooth(p,w[::-1]):p+=w[::-1][1:]
                elif not(start and not out) and D(p[0],w[-1])<12 and smooth(w,p):p=w[:-1]+p
                elif not(start and not out) and D(p[0],w[0])<12 and smooth(w[::-1],p):p=w[::-1][:-1]+p
                else:continue
                ways.pop(i);go=True;break
        out.append(p)
    return out
zones=[];skipped=[];extra=[]
for r in R:
    t=r['tags'];n={'from':[],'to':[],'device':[]};w=[]
    for m in r['members']:
        if m['type']=='node' and 'lat' in m and m['role'] in n:n[m['role']].append((m['lat'],m['lon']))
        elif m['type']=='way':w.append([(p['lat'],p['lon']) for p in m['geometry'] if p])
    f,o=n['from'],n['to'];single=len(f)==1==len(o)
    if 'educational' in str(t):skipped.append((r['id'],'not enforced'));continue
    one=False;width=35
    if w:
        P=chain(w,f[0] if single else None)
        if single and ln(P[0])>.85*D(f[0],o[0]) and D(P[0][-1],o[0])<400:one=True;P=P[:1]
    elif single:
        k=[f[0]]+sorted(n['device'],key=lambda d:D(d,f[0]))+[o[0]]
        P=[[p for i,p in enumerate(k) if i==0 or D(p,k[i-1])>5]];one=True;width=60
        if max(D(a,b) for a,b in zip(P[0],P[0][1:]))>900:skipped.append((r['id'],'no road shape'));continue
    else:skipped.append((r['id'],'no road shape'));continue
    P=[p for p in P if ln(p)>60];L=max(map(ln,P),default=0)
    if L<400:skipped.append((r['id'],'under 400 m'));continue
    # Points a few metres apart add size without helping.
    P=[[p for i,p in enumerate(q) if i in(0,len(q)-1) or i%2==0 or D(q[i-1],q[i+1])>40] for q in P]
    lim=limit(t.get('maxspeed'))
    z={'id':r['id'],'oneWay':one,'width':width,'lines':[[[round(a,5),round(b,5)] for a,b in p] for p in P]}
    if lim:z['limit']=lim
    zones.append(z)
    if len(P)==1:
        for k,(a,b) in enumerate([(P[0][0],P[0][1]),(P[0][-1],P[0][-2])][:1 if one else 2]):
            if not any(c.get('average') and D((c['lat'],c['lon']),a)<200 for c in cams+extra):
                c={'id':10**13+r['id']*10+k,'lat':round(a[0],6),'lon':round(a[1],6),'average':True,'travel':[bearing(a,b)]}
                if lim:c['limit']=lim
                extra.append(c)
json.dump(zones,open('work/zones.json','w'),separators=(',',':'))
json.dump(sorted(cams+extra,key=lambda c:c['lat']),open('work/cameras.json','w'),separators=(',',':'))
print(len(zones),'zones,',sum(z['oneWay'] for z in zones),'one way,',sum('limit' in z for z in zones),'with limit,',sum(len(z['lines'])>1 for z in zones),'in pieces;',len(extra),'start warnings added');print(skipped)
