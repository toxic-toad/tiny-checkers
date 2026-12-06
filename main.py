import json,os,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
D=((-1,1),(1,1),(-1,-1),(1,-1))
N=[[-1]*4 for _ in range(32)]
M=[-1]*1024
for i in range(32):
    r=i//4;f=(i%4)*2+r%2
    for d in range(4):
        a,b=D[d];x,y=f+a,r+b
        if not(0<=x<8 and 0<=y<8):continue
        t=y*4+(x-y%2)//2;N[i][d]=t
        x2,y2=x+a,y+b
        if 0<=x2<8 and 0<=y2<8:M[i*32+y2*4+(x2-y2%2)//2]=t
def gen(b,c):
    opp=(1,2) if c==3 else (3,4)
    fwd=(0,1) if c==1 else (2,3)
    caps=[]
    o0,o1=opp
    def rec(i,p,path):
        n=0
        for d in (range(4) if p%2==0 else fwd):
            m=N[i][d]
            if m<0 or (b[m]!=o0 and b[m]!=o1):continue
            t=N[m][d]
            if t<0 or b[t]:continue
            n+=1;o=b[m];b[i]=0;b[m]=0
            cr=p%2 and (t//4==7 if c==1 else t//4==0)
            b[t]=p+1 if cr else p
            if cr:caps.append(path+[t])
            else:rec(t,p,path+[t])
            b[t]=0;b[m]=o;b[i]=p
        if not n and len(path)>1:caps.append(path)
    for i in range(32):
        p=b[i]
        if p==c or p==c+1:rec(i,p,[i])
    if caps:return caps
    out=[]
    for i in range(32):
        p=b[i]
        if p!=c and p!=c+1:continue
        for d in (range(4) if p%2==0 else fwd):
            t=N[i][d]
            if t>=0 and not b[t]:out.append([i,t])
    return out
def ev(b,c):
    s=0
    for i in range(32):
        p=b[i]
        if p==1:s+=104+5*(i//4)
        elif p==2:s+=160
        elif p==3:s-=104+5*(7-i//4)
        elif p==4:s-=160
    return s if c==1 else -s
def app(b,x):
    p=b[x[0]];b[x[0]]=0
    for k in range(1,len(x)):
        m=M[x[k-1]*32+x[k]]
        if m>=0:b[m]=0
    e=x[-1]
    if p==1 and e>27:p=2
    if p==3 and e<4:p=4
    b[e]=p
def cp(x):return M[x[0]*32+x[1]]>=0
class Cut(Exception):pass
CAP=4200;CN=0
def srch(b,c,nc,d,a,be,pl):
    global CN
    CN+=1
    if CN>CAP:raise Cut()
    ms=gen(b,c)
    if not ms:return -900+pl
    if d<=0 and not cp(ms[0]):return ev(b,c)
    if d>0:d-=1
    if len(ms)>1:ms.sort(key=len,reverse=True)
    bs=-9999
    for x in ms:
        nb=b[:];app(nb,x)
        v=-srch(nb,4-c,0 if cp(x) else nc+1,d,-be,-a,pl+1)
        if v>bs:
            bs=v
            if v>a:
                a=v
                if a>=be:break
    return bs
def NAME(x):
    F="abcdefgh";o=""
    for i in x:o+=F[(i%4)*2+i//4%2]+str(i//4+1)
    return o
def pick(p):
    global CN
    s=p.split();b=[0 if z=='.' else "bBwW".index(z)+1 for z in s[0]]
    c=1 if s[1]=='b' else 3;nc=int(s[2])
    ms=gen(b,c)
    if len(ms)==1:return NAME(ms[0])
    ms.sort(key=len,reverse=True)
    best=ms[0]
    for d in range(1,14):
        CN=0
        try:
            sc=-9999;cur=None
            for x in ms:
                nb=b[:];app(nb,x)
                v=-srch(nb,4-c,0 if cp(x) else nc+1,d-1,-9999,9999,1)
                if v>sc:sc=v;cur=x
            if cur is not None:best=cur
        except Cut:break
    return NAME(best)
def post(p,b):
    q=urllib.request.Request(U+p,json.dumps(b).encode(),{"content-type":"application/json"})
    return json.load(urllib.request.urlopen(q))
while 1:
    g=post("/game",{})
    if g.get("status")=="done":print(g);break
    while g["status"]=="your_move":
        m=pick(g["position"])
        if m not in g.get("legal_moves",[m]):m=g["legal_moves"][0]
        g=post("/move",{"game":g["game"],"move":m})
