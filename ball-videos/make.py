#!/usr/bin/env python3
"""Ball-press video factory.
  python3 make.py plan --taken "2026-12-23T13:00Z,..." --count 2   -> next free slots (JSON)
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
def job(n):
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
    if n in FIRST:return FIRST[n]+TAGS
    name=job(n)[0][4:];fin=name.split(" - ")[-1];R=random.Random(n*31+7);key=next((k for k in("Spiral","Spike","Shark") if name.startswith(k)),"")
    return R.choice(CAPS[fin]*2+HOOK[key]+HOOK[""])+TAGS
def slots():
    n=0;d=START
    while True:
        for hh in ((9,13) if d.weekday()==6 else (13,20)):
            n+=1
            while n in USED_EARLY:n+=1
            yield n,datetime(d.year,d.month,d.day,hh,tzinfo=UK)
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
        if yt:out[-1].update(youtubeTitle=caption(n).replace(TAGS,"")+" #shorts",sameVideoOnTikTokAt=tt[0].isoformat())
    print(json.dumps(out,ensure_ascii=False,indent=1))
def retry(a,k):
    a=list(a)
    if k:a[0]=str(int(a[0])+k*5001);a[2]="0";a[10]=[".09","-.12",".15"][k%3]   # round, turning frame: nothing gets stuck behind the bars
    return a
def render(n,outdir):
    # a press can occasionally miss every ball: retry with another starting position
    for k in range(6):
        r=attempt(n,outdir,k)
        if r["ok"]:break
    print(json.dumps(r))
def attempt(n,outdir,k):
    os.makedirs(outdir,exist_ok=True);w="/tmp/ballwork";os.makedirs(w,exist_ok=True);exe=w+"/sim"
    if not os.path.exists(exe):subprocess.run(["gcc","-O3","-march=native","-ffast-math","-w",HERE+"/sim.c","-o",exe,"-lm"],check=True)
    name,e,a=job(n);a=retry(a,k);wav=f"{w}/{n}.wav";v=f"{w}/{n}.v.mp4";o=os.path.join(outdir,name+".mp4");a=[wav if x=="WAV" else x for x in a]
    env=dict(os.environ,FIN=e[0],BST=e[1],SPK=e[2],VAR=e[3])
    p=subprocess.Popen([exe]+a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
    r=subprocess.run("ffmpeg -v error -y -f rawvideo -pix_fmt yuv420p -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv".split()+[v],stdin=p.stdout)
    log=p.stderr.read().decode();p.wait();assert p.returncode==0 and r.returncode==0,log
    subprocess.run(["ffmpeg","-v","error","-y","-i",v,"-i",wav,"-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",o],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",o]));balls=int(log.split("N=")[1].split()[0])
    ok=60<=d<=95 and balls>800 and os.path.getsize(o)<95e6
    subprocess.run(["ffmpeg","-v","error","-y","-i",o,"-vf",f"fps=10/{d},scale=200:-2,tile=10x1","-frames:v","1",o[:-4]+".check.png"],check=True)
    return {"video":n,"file":o,"check_image":o[:-4]+".check.png","seconds":round(d,1),"balls":balls,"ok":ok,"tries":k+1}
A=argparse.ArgumentParser();S=A.add_subparsers(dest="c",required=True);p=S.add_parser("plan");p.add_argument("--taken",default="");p.add_argument("--count",type=int,default=2);p.add_argument("--youtube",action="store_true");r=S.add_parser("render");r.add_argument("n",type=int);r.add_argument("out")
if __name__=="__main__":
    z=A.parse_args();plan(z.taken,z.count,z.youtube) if z.c=="plan" else render(z.n,z.out)
