#!/usr/bin/env python3
"""Ball-press video factory.
  python3 make.py plan --taken "2026-12-23T13:00Z,..." --count 2   -> next free slots (JSON)
  python3 make.py render R12 OUTDIR                                -> renders challenge round 12
  python3 make.py review FILE.json --start YYYY-MM-DD              -> weekly: more of whichever challenge gets watched
  python3 make.py render 101 OUTDIR                                -> renders video 101 (about 1 minute)
Video numbers never run out: 1-100 are the original set, 101+ are generated from the number itself,
so the same number always gives the same video and different numbers give different videos."""
import sys,os,json,random,colorsys,subprocess,argparse
from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
HERE=os.path.dirname(os.path.abspath(__file__));UK=ZoneInfo("Europe/London")
START=date(2026,12,23);USED_EARLY={25,27}   # 25 and 27 went out on 22 Dec 2026 as tests
MECH=["Box Press","Triangle Iris","Square Iris","Pentagon Iris","Hexagon Iris","Diamond Jaws","Twin Pistons","Double Chamber","Ring Clamp","Wedge Press","Clock Hands","Cross Hands","Spiral Vortex","Spike Crusher","Spike Star","Spiral Coil","Shark Bite","Spiked Iris"]
FIN=["Shatter","Galaxy","Shockwave","Fireworks","Big Bang","Avalanche","Fountain","Starburst","Chain Pop","Slow Mo"]
ORDER=[12,13,0,15,8,14,1,16,10,17,5,12,2,13,6,15,11,14,3,16,9,17,7,4]
PAL=[("Ocean","0077FF 00C2FF 7FE7FF 0B4FB3"),("Neon","00E5FF 7C4DFF FF3D9A 3DFFA2 FFE14D"),("Mint","2EE6A6 B8FFE0 12A67A FFFFFF"),("Candy","FF5FA2 FFD1E8 8AD8FF FFF07A"),("Grape","8E44FF C99BFF 5A1FC2 FF7AF0"),("Lava","FF3B0A FF8A00 FFD000 B31200"),("Forest","2FA84F A8E05F 14703A F2E86D"),("Ice","E8F9FF 9BDCFF 4FB0F0 C8C8FF"),("Sunset","FF5E62 FF9966 FFD36E B24592"),("Toxic","B6FF00 39FF14 F7FF5A 00B050"),("Rainbow","FF3B3B FF9F1C FFE81C 2EDB5B 2E9BFF A24DFF"),("Gold","FFC93C FFE9A0 D98E04 FFFFFF"),("Bubblegum","FF77B7 FFB3DA C77DFF 7DE2FF"),("Tropical","00C9A7 FF6F61 FFD166 118AB2"),("Mono","FFFFFF B9BEC8 7C8494 E3E6EC"),("Peach","FFB48A FF8E72 FFE0C7 F25C54"),("Galaxy","5B5BFF A05BFF FF5BD0 5BE1FF"),("Lemon Lime","F9F871 C6F432 6BE675 FFFFFF"),("Royal","2F5BFF FFC93C FFFFFF 7FA0FF"),("Cherry","E0002D FF5C7A FFFFFF 90001C"),("Aqua Coral","19D3DA FF6B6B F7FFF7 FFE66D"),("Copper","E07A3F F4B183 A8482A FFE3C9"),("Lavender","B9A2FF E6DBFF 8067E0 FFC6EC"),("Arcade","FF2E63 08D9D6 FFE600 EAEAEA"),("Autumn","D1495B EDAE49 66A182 F4E3B2")]
CAPS={"Shatter":["Wait for the ring to break 👀","It can't hold forever","The last second though 💥"],"Galaxy":["It turns into a galaxy at the end 🌌","From 3 balls to a whole galaxy 🌀","Stay for the spiral 🌌"],"Shockwave":["Feel that shockwave 🌊","Ring after ring after ring","The waves at the end 😮"],"Fireworks":["The fireworks at the end 🎆","Watch until the fireworks 🎆","It saves the best for last 🎇"],"Big Bang":["Big bang in 3… 2… 1… 💥","Everything pulls in, then this","Wait for it to collapse 👀"],"Avalanche":["Then gravity switches on ⬇️","The avalanche at the end 😮","It all comes down"],"Fountain":["It turns into a fountain ⛲","Straight up at the end ⬆️","Didn't expect the fountain"],"Starburst":["Perfect star at the end ✨","Eight ways out ✨","The symmetry at the end 😌"],"Chain Pop":["Every single one pops 🫧","The popping at the end 🫧","Chain reaction from the middle out"],"Slow Mo":["That slow-mo ending 😮‍💨","Time stops at the end ⏸️","Slow it down right there"]}
HOOK={"Spiral":["The spiral gets everything 🌀","Can anything escape the spiral? 🌀"],"Spike":["Spikes vs balls, who wins?","Never trust the spikes"],"Shark":["The shark bites until it bursts 🦈","Feeding time 🦈"],"":["How many balls can it hold?","It doubles every single time","Guess the number at the end 👇","Oddly calming until the end"]}
FIRST={1:"Wait for the ring to break 👀",2:"It turns into a galaxy at the end 🌌",3:"3 balls. One press. Watch what happens",4:"The fireworks at the end 🎆",5:"Big bang in 3… 2… 1… 💥",6:"Rainbow avalanche 🌈",7:"How many balls can it hold?",8:"The shark bites until it bursts 🦈",9:"Every single one pops 🫧",10:"That slow-mo ending 😮‍💨"}
TAGS=" #satisfying #oddlysatisfying #simulation #physics #asmr"
# ---- daily challenge series: Round 1 is 24 Dec 2026; it takes the first TikTok slot and the YouTube Short each day
CH0=date(2026,12,24);MODES={1:"Guess the number",2:"Gold ball",3:"Colour battle"}
CTAGS=" #satisfying #simulation #physics #challenge #oddlysatisfying"
BATTLE=[[("Red","FF3B3B"),("Blue","2E8BFF"),("Yellow","FFD91C"),("Green","2EDB5B")],[("Pink","FF5FA2"),("Cyan","19D3E8"),("Orange","FF8A1F"),("White","F4F4F4")],[("Purple","9B4DFF"),("Yellow","FFD91C"),("Red","FF3B3B"),("Cyan","19D3E8")]]
def mode_on(day):
    """weights.json holds [{"from":"YYYY-MM-DD","weights":{"1":1,"2":1,"3":1}},...]; the last entry on or before the day applies."""
    W=[{"from":CH0.isoformat(),"weights":{"1":1,"2":1,"3":1}}]
    p=os.path.join(HERE,"weights.json")
    if os.path.exists(p):W+=json.load(open(p))
    e=[w for w in W if w["from"]<=day.isoformat()][-1];cur={int(k):0 for k in e["weights"]};tot=sum(e["weights"].values());d=date.fromisoformat(e["from"])
    while True:
        for k in cur:cur[k]+=e["weights"][str(k)]
        m=max(cur,key=lambda k:(cur[k],-k));cur[m]-=tot
        if d==day:return m
        d+=timedelta(days=1)
def rday(r):return CH0+timedelta(days=r-1)
def nmax(r):return random.Random(r*4177+3).choice([random.Random(r*991).randrange(620,1500),random.Random(r*577).randrange(1500,2900),random.Random(r*313).randrange(2900,4300)])
def round_job(r):
    R=random.Random(r*6151+11);mo=mode_on(rday(r));m=ORDER[(r*5+7)%24];f=(r*3+r//10)%10
    if mo==2 and m in(1,2,3,4,7,11,12,17):m=[0,13,5,16,10,8,14,15][r%8]   # presses that sweep up everything end the gold ball too soon
    if mo==3:nm=R.choice(BATTLE);names=[x[0] for x in nm];c=[x[1] for x in nm]
    else:
        name,p=R.choice([x for x in PAL if x[0] in ("Ocean","Grape","Ice","Mint","Galaxy","Cherry","Lavender","Bubblegum","Mono")]) if mo==2 else PAL[(r*7)%25]
        names=[name];c=p.split();R.shuffle(c)
    sides=0 if m in(10,11,13,15) else R.choice([0,0,0,6,8]);K=R.choice([15,16,17,18]);T=round(R.uniform(3.6,3.9),2)
    if (K-1+.685)*T+5.1<61.5:K+=1
    a=[90000+r*53,m,sides,R.choice([0,0,3]),R.randrange(5),R.randrange(5),K,T,nmax(r) if mo==1 else R.randrange(1400,2400),round(R.uniform(-.7,.7),3),R.choice([.05,-.06,.09,-.10,.15,-.15]),R.choice([0,0,0,.35]),R.choice([261.6,293.7,329.6,349.2,392.0]),R.randrange(5),"000000","5a5650","WAV",-1]+c
    return "Round %03d %s - %s - %s"%(r,MODES[mo],MECH[m],FIN[f]),[str(f),str(R.randrange(5)),"0",str(round(R.random()*.99,2))],[str(x) for x in a],mo,names,K,MECH[m]
def record(r):
    b=[(nmax(q),q) for q in range(1,r) if mode_on(rday(q))==1];return max(b) if b else None
def rcaption(r):
    mo=mode_on(rday(r));R=random.Random(r*83+1);rec=record(r)
    if mo==1:return R.choice(["Guess the final number 🔢","It starts with 3 balls. How many at the end? 🔢","Lock in your guess before it bursts 🔢"])+" Round %d"%r+(" (record: {:,})".format(rec[0]) if rec else "")
    if mo==2:return R.choice(["The gold ball has 5 lives. Does it make it? 🟡","Keep your eye on the gold ball 🟡","Will the gold ball survive? 🟡"])+" Round %d"%r
    n=round_job(r)[4];return R.choice(["Pick a colour. Who wins? 🎨","Which colour takes over? 🎨"])+" %s, %s, %s or %s? Round %d"%(*[x.lower() for x in n],r)
def overlay(r,path):
    from PIL import Image,ImageDraw,ImageFont
    import struct
    _,_,a,mo,names,K,mech=round_job(r);F=lambda z:ImageFont.truetype(os.path.join(HERE,"font.ttf"),z)
    def t(txt,z,col="#FFFFFF",st=None,maxw=960):
        st=max(4,z//12) if st is None else st;L=txt.split("\n")
        while True:
            f=F(z);w=max(int(f.getlength(x)) for x in L)
            if w+2*st<=maxw:break
            z-=2
        lh=int(z*1.08);im=Image.new("RGBA",(w+2*st+4,lh*len(L)+2*st+6),(0,0,0,0));d=ImageDraw.Draw(im)
        for i,x in enumerate(L):d.text((im.width/2,st+2+lh*(i+.5)),x,font=f,fill=col,anchor="mm",stroke_width=st,stroke_fill="#000000")
        return im
    e=Image.new("RGBA",(1,1));S=[e]*85;rec=record(r)
    S[0]=t("Round %d: %s"%(r,mech),42,"#C9C4BC")
    S[1]=t({1:"Guess the\nfinal number",2:"The gold ball\nhas 5 lives",3:"Pick a colour.\nWho wins?"}[mo],76)
    S[2]=t({1:"balls",2:"lives left",3:" "}[mo],40,"#C9C4BC")
    for b,z in((3,150),(14,290),(25,38)):
        for i,g in enumerate("0123456789,"):S[b+i]=t(g,z)
    if mo==1:
        S[37]=t("final number",56,"#FFC21A");me=int(a[8]);S[38]=t("New record!" if rec and me>rec[0] else "Record: {:,} (round {})".format(*rec) if rec else "First number to beat",50,"#FFC21A")
    if mo==2:S[37]=t("It survived!",120,"#FFC21A");S[38]=t("Out of lives",120,"#FF6B6B")
    for k in range(1,21):S[39+k]=t("Press %d of %d"%(k,K),40,"#C9C4BC");
    if mo==2:
        for k in range(1,21):S[60+k]=t("Out on press %d"%k,40,"#FF6B6B")
    if mo==3:
        for i,x in enumerate(names):S[81+i]=t(x+" wins!",130,"#"+a[18+i])
    with open(path,"wb") as h:
        h.write(struct.pack("<i",len(S)))
        for im in S:h.write(struct.pack("<ii",*im.size)+im.tobytes())
def fmt(due,yt):
    """Format of a post, from its time: 0 plain, 1-3 challenge."""
    t=datetime.fromisoformat(due.replace("Z","+00:00")).astimezone(UK);first=9 if t.weekday()==6 else 13
    return mode_on(t.date()) if t.date()>=CH0 and (yt or t.hour==first) else 0
def review(path,start):
    """path: JSON list of {"dueAt","youtube":bool,"views","avgWatch"(optional)}. Posts under 48 hours old are ignored."""
    P=[p for p in json.load(open(path)) if datetime.now(timezone.utc)-datetime.fromisoformat(p["dueAt"].replace("Z","+00:00"))>timedelta(hours=48)]
    G={m:[] for m in(0,1,2,3)};raw={m:[] for m in G}
    for ch in(True,False):
        q=[p for p in P if bool(p["youtube"])==ch];v=sorted(p["views"] for p in q)
        if not v:continue
        med=max(1,v[len(v)//2])
        for p in q:m=fmt(p["dueAt"],ch);G[m].append(min(p["views"]/med,5));raw[m].append(p["views"])
    mean=lambda x:round(sum(x)/len(x),2) if x else None
    out={"formats":{(MODES.get(m) or "Plain"):{"posts":len(G[m]),"totalViews":sum(raw[m]),"score":mean(G[m])} for m in G}}
    if min(len(G[m]) for m in(1,2,3))<3:out["changed"]=False;out["why"]="Not enough posts yet (needs 3 of each challenge, at least 48 hours old)"
    else:
        lo=max(.05,min(mean(G[m]) for m in(1,2,3)));w={str(m):max(1,min(3,round(mean(G[m])/lo))) for m in(1,2,3)}
        p=os.path.join(HERE,"weights.json");W=json.load(open(p)) if os.path.exists(p) else [];now=W[-1]["weights"] if W else {"1":1,"2":1,"3":1}
        out["changed"]=w!=now
        if w!=now:
            W=[x for x in W if x["from"]<start]+[{"from":start,"weights":w}];json.dump(W,open(p,"w"),indent=1)
        out["weights"]={MODES[int(k)]:v for k,v in w.items()};out["from"]=start
    print(json.dumps(out,ensure_ascii=False,indent=1))
def job(n):
    if str(n)[0]=="R":return round_job(int(str(n)[1:]))[:3]
    n=int(n)
    if n<=100:
        p=open(os.path.join(HERE,"first100.txt"),encoding="utf-8").read().splitlines()[n-1].split("|")
        return p[1],p[2:6],p[6:]
    i=n-1;R=random.Random(n*7919+5);m=ORDER[i%24];f=(i+i//10*3+i//100)%10;name,pal=PAL[(i*7+(i//25)*3+i//100)%25];c=pal.split();R.shuffle(c)
    sides=0 if m in(10,11,13,15) else R.choice([0,0,0,6,8,4]);spk=R.choice([10,14,18]) if sides==0 and m in(0,1,2,3,5,8,10,11) and R.random()<.4 else 0
    K=R.choice([16,17,18,19]);T=round(R.uniform(3.6,4.1),2)
    if (K-1+.685)*T+3.7<62:K+=1
    h,l,s=colorsys.rgb_to_hls(*[int(c[0][j:j+2],16)/255 for j in(0,2,4)]);hx=lambda q:''.join('%02x'%int(x*255) for x in q)
    bg='000000' if R.random()<.5 else hx(colorsys.hls_to_rgb(h,.022,min(s,.55)));ring=hx(colorsys.hls_to_rgb(h,.36,min(s,.35)))
    a=[1000+n*37,m,sides,R.choice([0,0,0,1,3]),R.randrange(5),R.randrange(5),K,T,R.randrange(1500,2300,50),round(R.choice([0,0,R.uniform(-.7,.7),1.5708]),3),round(R.choice([0,.04,-.05,.09,-.1,.15,-.15]),3),R.choice([0,0,0,.35,.7]),R.choice([261.6,293.7,329.6,349.2,392.0,220.0]),R.randrange(5),bg,ring,"WAV",-1]+c
    return "%03d %s - %s - %s"%(n,MECH[m],name,FIN[f]),[str(f),str(R.randrange(5)),str(spk),str(round(R.random()*.99,2))],[str(x) for x in a]
def caption(n):
    if str(n)[0]=="R":return rcaption(int(n[1:]))+CTAGS
    if n in FIRST:return FIRST[n]+TAGS
    name=job(n)[0][4:];fin=name.split(" - ")[-1];R=random.Random(n*31+7);key=next((k for k in("Spiral","Spike","Shark") if name.startswith(k)),"")
    return R.choice(CAPS[fin]*2+HOOK[key]+HOOK[""])+TAGS
def slots():
    n=0;d=START
    while True:
        for hh in ((9,13) if d.weekday()==6 else (13,20)):
            n+=1
            while n in USED_EARLY:n+=1
            yield ("R%d"%((d-CH0).days+1) if d>=CH0 and hh==(9 if d.weekday()==6 else 13) else n),datetime(d.year,d.month,d.day,hh,tzinfo=UK)
        d+=timedelta(days=1)
def shorts():   # one YouTube Short a day at 18:00: the same video as that day's first TikTok
    last=None
    for n,t in slots():
        if t.date()!=last:
            last=t.date();yield n,t.replace(hour=18),t
def plan(taken,count,yt=False):
    now=datetime.now(timezone.utc)+timedelta(minutes=45);T=set()
    for t in filter(None,taken.split(",")):T.add(datetime.fromisoformat(t.strip().replace("Z","+00:00")).astimezone(timezone.utc).strftime("%Y%m%d%H%M"))
    out=[]
    for n,t,*tt in (shorts() if yt else slots()):
        if t<now or t.astimezone(timezone.utc).strftime("%Y%m%d%H%M") in T:continue
        if len(out)>=count:break
        out.append({"video":n,"title":job(n)[0],"dueAt":t.isoformat(),"caption":caption(n)})
        if yt:out[-1].update(youtubeTitle=caption(n).split(" #")[0]+" #shorts",sameVideoOnTikTokAt=tt[0].isoformat())
    print(json.dumps(out,ensure_ascii=False,indent=1))
def retry(a,k):
    a=list(a)
    if k:a[0]=str(int(a[0])+k*5001);a[2]="0";a[10]=[".09","-.12",".15"][k%3]   # round, turning frame: nothing gets stuck behind the bars
    return a
def render(n,outdir):
    # a press can occasionally miss every ball: retry with another starting position
    for k in range(1 if str(n)[0]=="R" else 6):
        r=attempt(n,outdir,k)
        if r["ok"]:break
    print(json.dumps(r))
def pick(n,exe):
    """Challenge rounds: try starting positions until the round is a good one (right count, tense gold ball). Quick: nothing is drawn."""
    name,e,a,mo,names,K,mech=round_job(int(n[1:]));ov="/tmp/ballwork/%s.ov"%n;overlay(int(n[1:]),ov);best=None
    for k in range(16):
        b=list(a);b[0]=str(int(a[0])+k*7001);q=["/tmp/ballwork/pick.wav" if x=="WAV" else x for x in b];q[17]="1"
        r=subprocess.run([exe]+q,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,FIN=e[0],BST=e[1],SPK=e[2],VAR=e[3],MODE=str(mo),OVR=ov,PRE="1")).stderr.decode()
        N=int(r.split("N=")[1].split()[0]);L=int(r.split("lives=")[1].split()[0]);o=int(r.split("out=")[1].split()[0])
        if N!=int(a[8]):continue
        ld=int(r.split("lead=")[1].split()[0])
        if mo==2:ld=K+1 if L else o
        if best is None or (mo in(2,3) and ld>bl):best=b;bl=ld
        if mo==3 and ld<K*.55:continue
        if mo!=2 or L in(1,2) or (L==0 and o>=K-3):return b,e,mo,ov
    assert best,"no good start found";return best,e,mo,ov
def attempt(n,outdir,k):
    os.makedirs(outdir,exist_ok=True);w="/tmp/ballwork";os.makedirs(w,exist_ok=True);exe=w+"/sim"
    if not os.path.exists(exe):subprocess.run(["gcc","-O3","-march=native","-ffast-math","-w",HERE+"/sim.c","-o",exe,"-lm"],check=True)
    name,e,a=job(n);mo=0;ov=""
    if str(n)[0]=="R":a,e,mo,ov=pick(n,exe)
    else:a=retry(a,k)
    wav=f"{w}/{n}.wav";v=f"{w}/{n}.v.mp4";o=os.path.join(outdir,name+".mp4");a=[wav if x=="WAV" else x for x in a]
    env=dict(os.environ,FIN=e[0],BST=e[1],SPK=e[2],VAR=e[3],MODE=str(mo),OVR=ov)
    p=subprocess.Popen([exe]+a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
    r=subprocess.run("ffmpeg -v error -y -f rawvideo -pix_fmt yuv420p -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv".split()+[v],stdin=p.stdout)
    log=p.stderr.read().decode();p.wait();assert p.returncode==0 and r.returncode==0,log
    subprocess.run(["ffmpeg","-v","error","-y","-i",v,"-i",wav,"-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",o],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",o]));balls=int(log.split("N=")[1].split()[0])
    ok=60<=d<=95 and balls>(600 if mo else 800) and os.path.getsize(o)<95e6
    subprocess.run(["ffmpeg","-v","error","-y","-i",o,"-vf",f"fps=10/{d},scale=200:-2,tile=10x1","-frames:v","1",o[:-4]+".check.png"],check=True)
    return {"video":n,"file":o,"check_image":o[:-4]+".check.png","seconds":round(d,1),"balls":balls,"ok":ok,"tries":k+1}
A=argparse.ArgumentParser();S=A.add_subparsers(dest="c",required=True);p=S.add_parser("plan");p.add_argument("--taken",default="");p.add_argument("--count",type=int,default=2);p.add_argument("--youtube",action="store_true");r=S.add_parser("render");r.add_argument("n");r.add_argument("out");v=S.add_parser("review");v.add_argument("file");v.add_argument("--start",required=True)
if __name__=="__main__":
    z=A.parse_args();plan(z.taken,z.count,z.youtube) if z.c=="plan" else review(z.file,z.start) if z.c=="review" else render(z.n,z.out)
