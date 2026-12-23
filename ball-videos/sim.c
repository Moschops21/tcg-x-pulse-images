#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define W 1080
#define H 1920
#define S 440.f
#define CX 540.f
#define CY 900.f
#define PI 3.14159265f
#define MAXB 6000
#define SUB 5
typedef struct{float x,y;}V;
typedef struct{V a,b;float w;}Seg;
typedef struct{V v[24];int n;}Poly;
static uint32_t rs;static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs>>8)/16777216.f;}
static float cl(float a,float l,float h){return a<l?l:a>h?h:a;}
static float lerp(float a,float b,float t){return a+(b-a)*t;}
static float ss(float a,float b,float t){t=cl((t-a)/(b-a),0,1);return t*t*(3-2*t);}
// config
int mech,cont,style,armst,timbre,K,Nmax,npal,bgc,ringc;float T,phi0,omega,grav,root;int pal[8];int scale_id;
// balls
static float X[MAXB],Y[MAXB],VX[MAXB],VY[MAXB];static int C[MAXB];static signed char TR[MAXB];static int N;
static Seg sg[500],ps[500];static int ns;static Poly po[2];static int npo;
static void add(float ax,float ay,float bx,float by,float w){sg[ns++]=(Seg){{ax,ay},{bx,by},w};}
static const float BW=.024f;static float var=.5f;static int spk;
static void teeth(float ax,float ay,float bx,float by,int n,float d,float side,float off){ // zigzag along a->b, tips toward side*normal
  float dx=(bx-ax)/n,dy=(by-ay)/n,l=hypotf(dx,dy),nx=-dy/l*side*d,ny=dx/l*side*d;
  for(int i=0;i<n;i++){float x=ax+dx*(i+off),y=ay+dy*(i+off);add(x,y,x+dx*.5f+nx,y+dy*.5f+ny,.011f);add(x+dx*.5f+nx,y+dy*.5f+ny,x+dx,y+dy,.011f);}}
static void circ(Poly*p,float r){for(int k=0;k<16;k++){float A=2*PI*k/16;p->v[k]=(V){r*cosf(A),r*sinf(A)};}p->n=16;npo=1;}
static void arms(float t){
  float p=t/T-floorf(t/T);ns=0;npo=0;
  float c=ss(.28,.50,p)*(1-ss(.82,1.0,p));
  float q=p<.70?1-powf(cl((p-.53)/.15,0,1),1.7f):ss(.70,.82,p);if(q<.012)q=.012;
  float br=.05*sinf(p*2*PI);
  if(mech==0){float h=.23,w=.55,HH=lerp(.66,h,c),Wd=lerp(.92+br,w,c)*q,th=c*PI/2,ti=.45*sinf(PI*c);
    add(-Wd,-HH,3.5,-HH-ti*(p>.6?-1:1),BW);add(-Wd,-HH,-Wd-cosf(th)*2*h,-HH+sinf(th)*2*h,BW);
    add(Wd,HH,-3.5,HH+ti*(p>.6?-1:1),BW);add(Wd,HH,Wd+cosf(th)*2*h,HH-sinf(th)*2*h,BW);
    po[0]=(Poly){{{-Wd,-h},{Wd,-h},{Wd,h},{-Wd,h}},4};npo=1;
  }else if(mech<=4){int n=mech+2;float a=lerp(.93+br,n==3?.36:.46,c)*q,tw=(1-c)*.55*(p>.6?-1:1)+(1-q)*.9;float Rv=a/cosf(PI/n);
    for(int k=0;k<n;k++){float A=tw+2*PI*k/n,B=tw+2*PI*(k+1)/n;V u={Rv*cosf(A),Rv*sinf(A)},v={Rv*cosf(B),Rv*sinf(B)};float dx=cosf((A+B)/2+PI/2),dy=sinf((A+B)/2+PI/2);
      add(u.x,u.y,u.x+dx*3.5,u.y+dy*3.5,BW);po[0].v[k]=u;}po[0].n=n;npo=1;
  }else if(mech==5){float d=lerp(1.32+br,.58,c)*q,b=PI/4,L=.88;
    for(int s=-1;s<=1;s+=2){add(s*d,0,s*(d-L*cosf(b)),L*sinf(b),BW);add(s*d,0,s*(d-L*cosf(b)),-L*sinf(b),BW);add(s*d,0,s*3.5,0,BW);}
    po[0]=(Poly){{{-d,0},{0,-d},{d,0},{0,d}},4};npo=1;
  }else if(mech==6||mech==7){float h=mech==6?.25:.27,HH=lerp(.80+br,h,c),Wd=lerp(1.12,mech==6?.6:.68,c)*q;
    add(-3.5,-HH,3.5,-HH,BW);add(-3.5,HH,3.5,HH,BW);float hh=h-.03;
    for(int s=-1;s<=1;s+=2){float o=mech==7?.03:0;add(s*(Wd+o),-hh,s*(Wd+o),hh,BW);add(s*(Wd+o),0,s*3.5,0,BW*.7);}
    if(mech==6){po[0]=(Poly){{{-Wd,-h},{Wd,-h},{Wd,h},{-Wd,h}},4};npo=1;}
    else{add(0,-HH,0,HH,BW);po[0]=(Poly){{{0,-h},{Wd,-h},{Wd,h},{0,h}},4};po[1]=(Poly){{{-Wd,-h},{0,-h},{0,h},{-Wd,h}},4};npo=2;}
  }else if(mech==8){float ro=.5*q,o=lerp(.78+br,0,c);int m=8;
    for(int s=-1;s<=1;s+=2){for(int k=0;k<m;k++){float A=PI*k/m,B=PI*(k+1)/m;add(ro*cosf(A),s*(ro*sinf(A)+o),ro*cosf(B),s*(ro*sinf(B)+o),BW);}
      add(0,s*(ro+o),0,s*3.5,BW);}
    for(int k=0;k<16;k++){float A=2*PI*k/16;po[0].v[k]=(V){ro*cosf(A),ro*sinf(A)};}po[0].n=16;npo=1;
  }else if(mech==9){float al=.68,f=lerp(.86+br,.32,c),ya=lerp(-1.25,-.48,c);ya=f-(f-ya)*q;float L=1.06;
    add(-3.5,f,3.5,f,BW);add(0,ya,sinf(al)*L,ya+cosf(al)*L,BW);add(0,ya,-sinf(al)*L,ya+cosf(al)*L,BW);add(0,ya,0,-3.5,BW);
    float b=(f-ya)*tanf(al);po[0]=(Poly){{{0,ya},{b,f},{-b,f}},3};npo=1;
  }else if(mech==12){int n=3+(int)(var*3.99f);float a=lerp(.93+br,n==3?.38:.47,c)*q,tw=(1-c)*.9f*(p>.6?-1:1)+(1-q)*1.5f;float Rv=a/cosf(PI/n);
    for(int k=0;k<n;k++){float A=tw+2*PI*k/n,B=tw+2*PI*(k+1)/n;V u={Rv*cosf(A),Rv*sinf(A)},v={Rv*cosf(B),Rv*sinf(B)};po[0].v[k]=u;
      add(u.x,u.y,v.x,v.y,BW);float dir=(A+B)/2+PI/2,x=v.x,y=v.y,L=.085f;for(int z=0;z<26;z++){float x2=x+L*cosf(dir),y2=y+L*sinf(dir);add(x,y,x2,y2,.018f);x=x2;y=y2;dir+=.135f/(1+z*.05f);}}
    po[0].n=n;npo=1;
  }else if(mech==13){float d=.13f+.08f*var,h=lerp(.98+br*.5,.36,c)*q-powf(1-q,5)*d*.42f,hb=h+d;int n=7+(int)(var*5);float pw=3.f/n;
    add(-3.5,-hb,3.5,-hb,BW);add(-3.5,hb,3.5,hb,BW);teeth(-1.5,-hb,1.5,-hb,n,d,1,0);teeth(-1.5-pw*.5f,hb,1.5-pw*.5f,hb,n,d,-1,0);add(0,-hb,0,-3.5,BW);add(0,hb,0,3.5,BW);
    float hh=fmaxf(h,.006f);po[0]=(Poly){{{-1.6,-hh},{1.6,-hh},{1.6,hh},{-1.6,hh}},4};npo=1;
  }else if(mech==14){int n=5+(int)(var*4.99f);float ro=lerp(.90+br,.44,c)*q,ha=PI/n*.92f,tw=(1-c)*.35f+(1-q)*.35f;
    for(int k=0;k<n;k++){float A=2*PI*k/n+tw,x=ro*cosf(A),y=ro*sinf(A);add(x,y,x+3*cosf(A+ha),y+3*sinf(A+ha),.018f);add(x,y,x+3*cosf(A-ha),y+3*sinf(A-ha),.018f);}
    circ(&po[0],ro);
  }else if(mech==15){float ro=.46f*q,ar=lerp(.12f,1,c),turns=lerp(.05f,1.35f+var*.9f,c),st=-c*3.4f-(1-q)*3;int m=22;
    float rl=lerp(.86f,ro,c);for(int k=0;k<m;k++){float A=st+2*PI*ar*k/m,B=st+2*PI*ar*(k+1)/m;add(rl*cosf(A),rl*sinf(A),rl*cosf(B),rl*sinf(B),.020f);}
    int z=40;float a0=st+2*PI*ar;for(int k=0;k<z;k++){float u=(float)k/z,w=(float)(k+1)/z,A=a0+2*PI*turns*u,B=a0+2*PI*turns*w,r1=lerp(rl,.97f,u),r2=lerp(rl,.97f,w);add(r1*cosf(A),r1*sinf(A),r2*cosf(B),r2*sinf(B),.020f);}
    circ(&po[0],ro);
  }else if(mech==16){float d=.12f*(.35f+.65f*q),ri=.40f*q,ro=ri+d,o=lerp(.80+br,0,c);int m=8;
    for(int s=-1;s<=1;s+=2){for(int k=0;k<m;k++){float A=PI*k/m,B=PI*(k+1)/m,M=(A+B)/2;float x1=ro*cosf(A),y1=s*(ro*sinf(A)+o),x2=ro*cosf(B),y2=s*(ro*sinf(B)+o),x3=ri*cosf(M),y3=s*(ri*sinf(M)+o);
        add(x1,y1,x3,y3,.011f);add(x3,y3,x2,y2,.011f);add(x1,y1,x2,y2,BW);}add(0,s*(ro+o),0,s*3.5,BW);}
    circ(&po[0],ri);
  }else if(mech==17){int n=3+(int)(var*2.99f);float d=.10f*(.3f+.7f*q),a=lerp(.90+br,n==3?.32:.42,c)*q,tw=(1-c)*.55*(p>.6?-1:1)+(1-q)*.9;float ab=a+d,Rb=ab/cosf(PI/n),Rv=a/cosf(PI/n);
    for(int k=0;k<n;k++){float A=tw+2*PI*k/n,B=tw+2*PI*(k+1)/n;V u={Rb*cosf(A),Rb*sinf(A)},v={Rb*cosf(B),Rb*sinf(B)};float dx=cosf((A+B)/2+PI/2),dy=sinf((A+B)/2+PI/2);
      teeth(u.x,u.y,v.x,v.y,n==3?7:5,d,1,0);add(u.x,u.y,u.x+dx*3.5,u.y+dy*3.5,BW);po[0].v[k]=(V){Rv*cosf(A),Rv*sinf(A)};}po[0].n=n;npo=1;
  }else{int n=mech-9;float ha=lerp(n==1?.47*PI:.25*PI,n==1?.27*PI:.17*PI,c)*q;
    float spin=0,hl=lerp(.22,.985,c);for(int k=0;k<n;k++){float m=spin+2*PI*k/n;add(0,0,hl*cosf(m-ha),hl*sinf(m-ha),BW);add(0,0,hl*cosf(m+ha),hl*sinf(m+ha),BW);
      po[k].n=0;po[k].v[po[k].n++]=(V){0,0};for(int j=0;j<=6;j++){float A=m-ha+2*ha*j/6;po[k].v[po[k].n++]=(V){1.7*cosf(A),1.7*sinf(A)};}}npo=n;}
  int HD=mech==10||mech==11;float cyc=floorf(t/T)+ss(0,.30,p);
  float ph=phi0+omega*t+(HD?cyc*(mech==10?2.0f:1.1f):0),cs=cosf(ph),sn=sinf(ph);
  #define ROT(v) {float x=(v).x,y=(v).y;(v).x=x*cs-y*sn;(v).y=x*sn+y*cs;}
  for(int i=0;i<ns;i++){ROT(sg[i].a);ROT(sg[i].b);}
  for(int i=0;i<npo;i++)for(int k=0;k<po[i].n;k++)ROT(po[i].v[k]);
  if(spk){int n=spk;for(int k=0;k<n;k++){float A=2*PI*k/n+t*.12f,w=.075f;float x=.86f*cosf(A),y=.86f*sinf(A);add(.995f*cosf(A-w),.995f*sinf(A-w),x,y,.009f);add(x,y,.995f*cosf(A+w),.995f*sinf(A+w),.009f);}}
}
// audio
#define SR 44100
static float *AL,*AR;static int AN;
static const int SC[5][5]={{0,2,4,7,9},{0,3,5,7,10},{0,2,5,7,9},{0,4,5,7,11},{0,2,3,7,8}};
static float note(int d){int o=d/5;return root*powf(2,(o*12+SC[scale_id][d%5])/12.f);}
static void tone(float t,float f,float g,float pan,float dec,int tb){
  int s=t*SR,n=dec*6*SR;float r2[5]={2.76,2.0,4.0,1.5,3.01},a2[5]={.45,.3,.35,.25,.5};float gl=.7+.3*(1-pan),gr=.7+.3*(1+pan);
  for(int i=0;i<n&&s+i<AN;i++){float u=(float)i/SR,e=expf(-u/dec)*(1-expf(-u*2500));float ff=tb==3?f*(1+.5f*(1-expf(-u*40))):f;
    float v=sinf(2*PI*ff*u)+a2[tb]*expf(-u/dec)*sinf(2*PI*f*r2[tb]*u);if(tb==4)v+=.2f*sinf(2*PI*f*5.4f*u)*expf(-u*60);
    v*=e*g;AL[s+i]+=v*gl;AR[s+i]+=v*gr;}}
static void boom(float t,float g,float f0,float dec){int s=t*SR,n=dec*6*SR;float ph=0;for(int i=0;i<n&&s+i<AN;i++){float u=(float)i/SR;ph+=2*PI*f0*(1+2.5f*expf(-u*28))/SR;float v=g*sinf(ph)*expf(-u/dec);AL[s+i]+=v;AR[s+i]+=v;}}
static void whoosh(float t,float g,float len){int s=t*SR,n=len*SR;float l=0,m=0;for(int i=0;i<n&&s+i<AN;i++){float u=(float)i/n;float x=rnd()*2-1;float k=.02+.12*u*u;l+=k*(x-l);m+=.01*(l-m);float v=(l-m)*g*u*u;if(s+i>=0){AL[s+i]+=v;AR[s+i]+=v;}}}
static int clickn;static float clickT;static float curt;
static void click(float x,float y,float str){if(clickn>=2||str<.05)return;clickn++;
  float dens=cl(N/60.f,0,1);int d=5+(int)(cl(.5f-.5f*y,0,.999f)*8)+(rnd()<.3);
  float g=.16f*cl(.35f+str*.6f,0,1)*(1-.62f*dens);tone(curt,note(d),g,cl(x,-1,1),timbre==1?.045:.020+.022*(1-dens),timbre);}
// drawing
static uint8_t fb[H][W][4] __attribute__((aligned(64))),bg[H][W][4];
static uint8_t yuv[W*H*3/2];
static inline void px(int x,int y,int r,int g,int b,int a){uint8_t*p=fb[y][x];p[0]+=((r-p[0])*a)>>8;p[1]+=((g-p[1])*a)>>8;p[2]+=((b-p[2])*a)>>8;}
static const int AST[5][3]={{196,198,208},{232,186,92},{120,150,190},{214,140,110},{150,154,150}};
static void bar(V a,V b,float hw,int kind,int col,float al){// kind0 metal,1 solid
  float ax=CX+a.x*S,ay=CY+a.y*S,bx=CX+b.x*S,by=CY+b.y*S;hw*=S;float dx=bx-ax,dy=by-ay,L=sqrtf(dx*dx+dy*dy);if(L<.01)return;dx/=L;dy/=L;
  int y0=cl(floorf(fminf(ay,by)-hw-2),0,H-1),y1=cl(ceilf(fmaxf(ay,by)+hw+2),0,H-1);
  float nx=-dy,ny=dx;int flip=ny>0||(ny==0&&nx>0)?1:-1;if(fabsf(ny)<.02)flip=1;
  for(int y=y0;y<=y1;y++){
    // x range where |s|<hw+1 and t in [-hw-1,L+hw+1]
    float lo=0,hi=W-1,ry=y+.5f-ay;
    if(fabsf(nx)>1e-4){float u=(-hw-1-ry*ny)/nx+ax,v=(hw+1-ry*ny)/nx+ax;lo=fmaxf(lo,fminf(u,v));hi=fminf(hi,fmaxf(u,v));}else if(fabsf(ry*ny)>hw+1)continue;
    if(fabsf(dx)>1e-4){float u=(-hw-1-ry*dy)/dx+ax,v=(L+hw+1-ry*dy)/dx+ax;lo=fmaxf(lo,fminf(u,v));hi=fminf(hi,fmaxf(u,v));}
    for(int x=(int)lo;x<=(int)hi;x++){float rx=x+.5f-ax,s=rx*nx+ry*ny,t=rx*dx+ry*dy;
      float e=kind==0?hw:0;float cv=fminf(hw+.5f-fabsf(s),fminf(t+e+.5f,L+e+.5f-t));if(cv<=0)continue;if(cv>1)cv=1;
      if(kind==1){px(x,y,col>>16,col>>8&255,col&255,cv*al*256);continue;}
      float u=s*flip/hw;float sh=u<-.72?.62f:u<.05?1.08f-.18f*fabsf(u+.4f):.42f-.16f*u;
      float m=fmodf(t+4,132);if(m<2.2f)sh*=.45f;else if(fabsf(m-14)<3&&fabsf(s+hw*.4f*flip)<3)sh*=.55f;
      if(t<1.5f-e||t>L+e-1.5f)sh*=.6f;
      px(x,y,cl(AST[armst][0]*sh,0,255),cl(AST[armst][1]*sh,0,255),cl(AST[armst][2]*sh,0,255),cv*al*256);}}}
static uint8_t spr[8][16][64][64][4];static int sz;static float sprr=-1;
static void mkspr(float r){sprr=r;sz=2*(int)ceilf(r+ (style==1?3:1.5f))+1;if(sz>64)sz=64;float c0=sz/2;
  for(int c=0;c<npal;c++)for(int s=0;s<16;s++){float ox=c0+(s%4)/4.f+.125f,oy=c0+(s/4)/4.f+.125f;
    float R=pal[c]>>16,G=pal[c]>>8&255,B=pal[c]&255;
    for(int y=0;y<sz;y++)for(int x=0;x<sz;x++){float dx=x+.5f-ox,dy=y+.5f-oy,d=sqrtf(dx*dx+dy*dy),a=cl(r+.5f-d,0,1),k,wh=0;float u=d/r;
      if(style==0){k=1.06f-.55f*u*u*u-.12f*(dx+dy)/r;float hx=dx/r+.33f,hy=dy/r+.38f;wh=.85f*cl(1-(hx*hx+hy*hy)/.075f,0,1)+.18f*cl(1-(hx*hx+hy*hy)/.5f,0,1);}
      else if(style==1){float rg=cl(1-fabsf(d-r*.80f)/(r*.17f+.6f),0,1);k=1;wh=.35f*rg;a=cl(rg*1.6f,0,1);float gl=.42f*cl(1-u,0,1)+.20f;if(d<r&&a<gl)a=gl;float o=cl(1-(d-r)/3.f,0,1)*.25f;if(d>=r&&a<o)a=o;}
      else if(style==2){k=u>.74f?.62f:1.0f;}
      else{k=.55f+.55f*sqrtf(cl(1-u*u,0,1));wh=.30f*cl(1-((dx/r+.25f)*(dx/r+.25f)+(dy/r+.3f)*(dy/r+.3f))/.6f,0,1);}
      uint8_t*p=spr[c][s][y][x];p[0]=cl(lerp(R*k,255,wh),0,255);p[1]=cl(lerp(G*k,255,wh),0,255);p[2]=cl(lerp(B*k,255,wh),0,255);p[3]=a*255;}}}
static void ball(float x,float y,int c){float fx=CX+x*S,fy=CY+y*S;int ix=floorf(fx),iy=floorf(fy);int s=(int)((fx-ix)*4)+4*(int)((fy-iy)*4);int x0=ix-sz/2,y0=iy-sz/2;
  if(x0<0||y0<0||x0+sz>W||y0+sz>H){if(x0+sz<0||y0+sz<0||x0>=W||y0>=H)return;for(int j=0;j<sz;j++)for(int i=0;i<sz;i++){int X_=x0+i,Y_=y0+j;if(X_<0||Y_<0||X_>=W||Y_>=H)continue;uint8_t*p=spr[c][s][j][i];if(p[3])px(X_,Y_,p[0],p[1],p[2],p[3]+1);}return;}
  for(int j=0;j<sz;j++){uint8_t*q=fb[y0+j][x0],*p=spr[c][s][j][0];for(int i=0;i<sz*4;i+=4){int a=p[i+3];if(!a)continue;a++;q[i]+=((p[i]-q[i])*a)>>8;q[i+1]+=((p[i+1]-q[i+1])*a)>>8;q[i+2]+=((p[i+2]-q[i+2])*a)>>8;}}}
static void out(float fade){int f=cl(fade,0,1)*256;
  if(f<256)for(int i=0;i<W*H*4;i++)((uint8_t*)fb)[i]=((uint8_t*)fb)[i]*f>>8;
  uint8_t*Yp=yuv,*U=yuv+W*H,*Vv=U+W*H/4;
  #pragma GCC ivdep
  for(int i=0;i<W*H;i++){uint8_t*p=((uint8_t*)fb)+i*4;Yp[i]=(47*p[0]+157*p[1]+16*p[2]+4096+128)>>8;}
  for(int y=0;y<H;y+=2){uint8_t*a=fb[y][0],*b=fb[y+1][0];for(int x=0;x<W/2;x++){int r=a[x*8]+a[x*8+4]+b[x*8]+b[x*8+4],g=a[x*8+1]+a[x*8+5]+b[x*8+1]+b[x*8+5],l=a[x*8+2]+a[x*8+6]+b[x*8+2]+b[x*8+6];
    U[y/2*W/2+x]=(-26*r-87*g+112*l+131072+512)>>10;Vv[y/2*W/2+x]=(112*r-102*g-10*l+131072+512)>>10;}}
  fwrite(yuv,1,sizeof yuv,stdout);}
// container
static int csides;static V cv[400];static int ncv;static float apo;
static int contain(int i,float r){int h=0;if(!csides){float d2=X[i]*X[i]+Y[i]*Y[i],R=1-r;if(d2>R*R){float d=sqrtf(d2),nx=X[i]/d,ny=Y[i]/d;X[i]=nx*R;Y[i]=ny*R;float vn=VX[i]*nx+VY[i]*ny;if(vn>0){VX[i]-=1.96f*vn*nx;VY[i]-=1.96f*vn*ny;if(vn>.12f){click(nx,ny,vn);h=1;}}}}
  else for(int k=0;k<csides;k++){float A=2*PI*(k+.5f)/csides+(csides==4?PI/4+PI/4*0:0)+ (csides==4?-PI/2:0)+(csides==4?0:0);float nx=cosf(A),ny=sinf(A);if(csides==4){nx=k==0?1:k==1?-1:0;ny=k==2?1:k==3?-1:0;}
    float d=X[i]*nx+Y[i]*ny-(apo-r);if(d>0){X[i]-=d*nx;Y[i]-=d*ny;float vn=VX[i]*nx+VY[i]*ny;if(vn>0){VX[i]-=1.96f*vn*nx;VY[i]-=1.96f*vn*ny;if(vn>.12f)click(X[i],Y[i],vn);}}}
  return h;}
static void mkcont(){if(!csides){ncv=360;for(int i=0;i<=ncv;i++)cv[i]=(V){cosf(2*PI*i/ncv),sinf(2*PI*i/ncv)};return;}
  apo=csides==4?.90f:csides==6?.93f:.97f;V v[9];if(csides==4){v[0]=(V){apo,apo};v[1]=(V){-apo,apo};v[2]=(V){-apo,-apo};v[3]=(V){apo,-apo};}else for(int k=0;k<csides;k++){float R=apo/cosf(PI/csides),A=2*PI*k/csides;v[k]=(V){R*cosf(A),R*sinf(A)};}v[csides]=v[0];
  int m=360/csides;ncv=m*csides;for(int k=0;k<csides;k++)for(int j=0;j<m;j++)cv[k*m+j]=(V){lerp(v[k].x,v[k+1].x,(float)j/m),lerp(v[k].y,v[k+1].y,(float)j/m)};cv[ncv]=cv[0];}
static int inpoly(Poly*p,float x,float y,float*md,float*mx,float*my){float best=-9;for(int k=0;k<p->n;k++){V a=p->v[k],b=p->v[(k+1)%p->n];float ex=b.x-a.x,ey=b.y-a.y,l=sqrtf(ex*ex+ey*ey);if(l<1e-6)continue;float nx=ey/l,ny=-ex/l;float d=(x-a.x)*nx+(y-a.y)*ny;if(d>best){best=d;*mx=nx;*my=ny;}}*md=best;return best<0;}
static void wind(Poly*p){float A=0;for(int k=0;k<p->n;k++){V a=p->v[k],b=p->v[(k+1)%p->n];A+=a.x*b.y-b.x*a.y;}if(A<0)for(int i=0;i<p->n/2;i++){V t=p->v[i];p->v[i]=p->v[p->n-1-i];p->v[p->n-1-i]=t;}}
static int head[200*200],nxt[MAXB];
typedef struct{V a,b;float x,y,vx,vy,an,va;}Fr;static Fr fr[200];static int nfr;
typedef struct{float x,y,t;int c;}Fl;static Fl fl[8];static int nfl;
static int fin,bst;static float rel[MAXB];static int grp[MAXB];static float ox_[MAXB],oy_[MAXB];static int dead[MAXB];
typedef struct{float x,y,vx,vy,t;int c;}Sp;static Sp sk[14000];static int nsk;
static float tw=1;static int st2=0,wv=0;static V tg_[8];
// challenge modes: 1 guess the number, 2 gold ball with 5 lives, 3 colour battle
static int mode,lives=5,outpress,K0;static signed char GD[MAXB];static int cnt[8],lead=-1,lastlead;
typedef struct{int w,h;uint8_t*p;}Spr;static Spr sp_[128];static int nsp;
static void loadov(const char*f){FILE*h=fopen(f,"rb");if(!h){fprintf(stderr,"no overlay\n");exit(3);}fread(&nsp,4,1,h);for(int i=0;i<nsp;i++){fread(&sp_[i].w,4,1,h);fread(&sp_[i].h,4,1,h);sp_[i].p=malloc(sp_[i].w*sp_[i].h*4);fread(sp_[i].p,4,sp_[i].w*sp_[i].h,h);}fclose(h);}
static void blit(int i,float cx,float cy,float al){if(i>=nsp||al<=0)return;Spr*q=&sp_[i];int x0=cx-q->w/2.f,y0=cy-q->h/2.f;for(int y=0;y<q->h;y++)for(int x=0;x<q->w;x++){int X_=x0+x,Y_=y0+y;if(X_<0||Y_<0||X_>=W||Y_>=H)continue;uint8_t*p=q->p+(y*q->w+x)*4;if(p[3])px(X_,Y_,p[0],p[1],p[2],(int)((p[3]+1)*fminf(al,1)));}}
static void num(int base,int n,float cx,float cy,float al,int left){char b[16],o[24];sprintf(b,"%d",n);int L=strlen(b),k=0;for(int i=0;i<L;i++){if(i&&(L-i)%3==0)o[k++]=10;o[k++]=b[i]-'0';}float w=0;for(int i=0;i<k;i++)w+=(sp_[base+o[i]].w-sp_[base+o[i]].h*.13f);float x=left?cx:cx-w/2;for(int i=0;i<k;i++){float q=(sp_[base+o[i]].w-sp_[base+o[i]].h*.13f);blit(base+o[i],x+q/2,cy,al);x+=q;}}
static void disc(float x,float y,float r,int col,float al,int hollow){for(int yy=y-r-1;yy<=y+r+1;yy++)for(int xx=x-r-1;xx<=x+r+1;xx++)if(xx>=0&&yy>=0&&xx<W&&yy<H){float dx=xx+.5f-x,dy=yy+.5f-y,d=sqrtf(dx*dx+dy*dy),a=cl(r+.5f-d,0,1);if(hollow)a*=cl(d-r+4.5f,0,1);if(a<=0)continue;float u=d/r,k=hollow?1:1.08f-.45f*u*u*u,hx=dx/r+.33f,hy=dy/r+.38f,wh=hollow?0:.8f*cl(1-(hx*hx+hy*hy)/.09f,0,1);
  px(xx,yy,cl(lerp((col>>16)*k,255,wh),0,255),cl(lerp((col>>8&255)*k,255,wh),0,255),cl(lerp((col&255)*k,255,wh),0,255),a*al*256);}}
static void glow(float x,float y,float R,int col,float g){for(int yy=cl(y-R,0,H-1);yy<cl(y+R,0,H);yy++)for(int xx=cl(x-R,0,W-1);xx<cl(x+R,0,W);xx++){float d=((xx-x)*(xx-x)+(yy-y)*(yy-y))/(R*R);if(d<1){float k=(1-d)*(1-d)*g;uint8_t*p=fb[yy][xx];p[0]=cl(p[0]+(col>>16)*k,0,255);p[1]=cl(p[1]+(col>>8&255)*k,0,255);p[2]=cl(p[2]+(col&255)*k,0,255);}}}
int main(int c,char**v){mode=getenv("MODE")?atoi(getenv("MODE")):0;if(mode)loadov(getenv("OVR"));fin=atoi(getenv("FIN"));bst=atoi(getenv("BST"));spk=atoi(getenv("SPK"));var=atof(getenv("VAR"));int i=1;rs=atoi(v[i++])*7919+12345;mech=atoi(v[i++]);csides=atoi(v[i++]);style=atoi(v[i++]);armst=atoi(v[i++]);timbre=atoi(v[i++]);K=atoi(v[i++]);T=atof(v[i++]);Nmax=atoi(v[i++]);phi0=atof(v[i++]);omega=atof(v[i++]);grav=atof(v[i++]);root=atof(v[i++]);scale_id=atoi(v[i++]);bgc=strtol(v[i++],0,16);ringc=strtol(v[i++],0,16);char*wav=v[i++];int still=atoi(v[i++]);while(i<c)pal[npal++]=strtol(v[i++],0,16);
  for(int j=0;j<20;j++)rnd();mkcont();
  float tail=(float[]){3.9,4.8,4.3,4.6,4.0,4.6,4.8,4.0,3.7,4.1}[fin],tc=(K-1)*T+.685f*T,tot=tc+(tail+=mode?1.4f:0);AN=tot*SR;AL=calloc(AN+10,4);AR=calloc(AN+10,4);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){fb[y][x][0]=bgc>>16;fb[y][x][1]=bgc>>8;fb[y][x][2]=bgc;}
  static uint8_t bg0[H][W][4];memcpy(bg0,fb,sizeof fb);
  for(int k=0;k<ncv;k++)bar(cv[k],cv[k+1],.0055,1,ringc,1);memcpy(bg,fb,sizeof fb);
  float sp=.62f;float r=.034f;N=3;for(int j=0;j<N;j++){float a=rnd()*6.28;X[j]=.5*cosf(a+j*2.1);Y[j]=.5*sinf(a+j*2.1);float b=rnd()*6.28;VX[j]=sp*cosf(b);VY[j]=sp*sinf(b);C[j]=0;}if(mode==2)GD[0]=1;if(mode==3){N=npal*2;for(int j=0;j<N;j++){float a=2*PI*j/N+.6f;X[j]=.5f*cosf(a);Y[j]=.5f*sinf(a);float b=rnd()*6.28f;VX[j]=sp*cosf(b);VY[j]=sp*sinf(b);C[j]=j%npal;}}float N0=N;
  int F=tot*30;float dt=1.f/30/SUB;int broke=0;int lastc=0,curc=0;float grow=powf(Nmax/N0,1.f/K);arms(0);memcpy(ps,sg,sizeof sg);
  int enclosed=0,crushed=0,cyc=0;float tb=0;
  for(int f=0;f<F;f++){clickn=0;
    for(int s=0;s<SUB;s++){float t=(f+(float)s/SUB)/30;curt=t;float p=t/T-floorf(t/T);int k=t/T;if(k!=cyc){cyc=k;crushed=0;}
      memcpy(ps,sg,sizeof sg);arms(t);for(int j=0;j<npo;j++)wind(&po[j]);
      float rt=fminf(.034f,sqrtf(.60f/ fmaxf(N,1)));r+=(rt-r)*.02f;
      float u=broke?t-tb:0;
      tw=1;if(broke&&fin==9)tw=u<.30f?1:u<.45f?lerp(1,.07f,(u-.30f)/.15f):u<1.9f?.07f:lerp(.07f,1.5f,cl((u-1.9f)/.25f,0,1));
      if(broke&&fin==9&&!st2&&u>1.85f){st2=1;boom(t,.8,52,.35);whoosh(t-.5f,1.2,.5);}
      if(broke&&fin==2&&wv<5&&u>=wv*.30f){fl[nfl=wv%8]=(Fl){0,0,t,rnd()*npal};nfl++;boom(t,.6,50+wv*9,.18);for(int z=0;z<3;z++)tone(t,note(5+wv*2+z*2),.14,0,.25,1);wv++;}
      if(broke&&fin==3)while(wv<7&&u>=.85f+wv*.17f){fl[wv]=(Fl){tg_[wv].x,tg_[wv].y,t,rnd()*npal};nfl=wv+1;boom(t,.55,60+wv*6,.16);for(int z=0;z<9;z++)tone(t+.05f*rnd()+z*.03f,1800+rnd()*3500,.05,tg_[wv].x,.04,4);tone(t,note(6+wv),.16,tg_[wv].x,.3,1);wv++;}
      if(broke&&fin==4&&!st2&&u>1.0f){st2=1;fl[0]=(Fl){0,0,t,curc};nfl=1;boom(t,1.1,40,.6);for(int z=0;z<5;z++)tone(t,note(5+z*2),.16,z*.4f-.8f,.7,1);for(int z=0;z<40;z++)tone(t+rnd()*.7f,1700+rnd()*4000,.05,rnd()*2-1,.04,4);
        for(int j=0;j<N;j++){float a=rnd()*2*PI,q=.25f+1.75f*rnd();VX[j]=q*cosf(a);VY[j]=q*sinf(a);}for(int j=0;j<nfr;j++){float a=rnd()*2*PI,q=.8+1.6*rnd();fr[j].vx=q*cosf(a);fr[j].vy=q*sinf(a);}}
      for(int j=0;j<N;j++){
        if(broke){float l=hypotf(X[j],Y[j])+1e-4f,nx=X[j]/l,ny=Y[j]/l,ax=0,ay=0,kk=0;
          if(fin==1){kk=6;float o=.02f+.20f*u,w=1.9f*l*cl(u*2.5f,0,1),th=atan2f(Y[j],X[j]),sh=-sinf(3*th+5.5f*l-4.2f*u)*1.1f*cl(u*1.5f,0,1)*fminf(l*1.6f,1);w+=sh;ax=nx*o-ny*w;ay=ny*o+nx*w;}
          else if(fin==2){if(u<rel[j]){kk=9;}else{kk=6;ax=nx*1.15f;ay=ny*1.15f;}}
          else if(fin==3){V g=tg_[grp[j]];if(u<rel[j]){kk=8;ax=(g.x+(ox_[j]*.09f)-X[j])*5;ay=(g.y+(oy_[j]*.09f)-Y[j])*5;}else if(!dead[j]){dead[j]=1;float a=rnd()*2*PI,q=1.45f*powf(rnd(),.35f);VX[j]=q*cosf(a);VY[j]=q*sinf(a);}else{VY[j]+=.75f*dt;VX[j]*=1-.7f*dt;VY[j]*=1-.7f*dt;}}
          else if(fin==4){if(!st2){kk=10;float pull=u<.12f?0:3.2f*u;float ll=l-.05f*sqrtf((j%97)/97.f)*1.5f;ax=-nx*ll*pull*1.9f-ny*l*2.6f*u;ay=-ny*ll*pull*1.9f+nx*l*2.6f*u;}}
          else if(fin==5){VY[j]+=3.4f*dt;}
          else if(fin==6){if(u<rel[j]){kk=5;ax=(.10f*((j%31)/15.f-1)-X[j])*2.6f;ay=(1.05f-.004f*(j%50)-Y[j])*2.6f;}else if(!dead[j]){dead[j]=1;VX[j]=(rnd()+rnd()-1)*.75f;VY[j]=-(2.9f+1.2f*rnd());}else VY[j]+=2.7f*dt;}
          else if(fin==7){float pp=-X[j]*oy_[j]+Y[j]*ox_[j];kk=7;float wd=.11f*((j%41)/20.f-1);ax=ox_[j]*rel[j]+oy_[j]*(pp-wd)*3;ay=oy_[j]*rel[j]-ox_[j]*(pp-wd)*3;}
          else if(fin==8){kk=3;if(!dead[j]&&u>=rel[j]){dead[j]=1;for(int z=0;z<5&&nsk<14000;z++){float a=rnd()*2*PI,q=.25f+.8f*rnd();sk[nsk++]=(Sp){X[j],Y[j],q*cosf(a)+nx*.35f,q*sinf(a)+ny*.35f,t,C[j]};}
              if(rnd()<.10f)tone(t,note(5+(int)(l*8)),.09,nx*.8f,.03,2);}}
          if(kk>0){VX[j]+=(ax-VX[j])*cl(kk*dt,0,1);VY[j]+=(ay-VY[j])*cl(kk*dt,0,1);}
        }
        VY[j]+=grav*dt*(broke?0:1);X[j]+=VX[j]*dt*tw;Y[j]+=VY[j]*dt*tw;
        if(broke&&fin==5){float fy=2.27f-r;if(Y[j]>fy){Y[j]=fy;if(VY[j]>.5f)click(X[j],.6,VY[j]*.6f);VY[j]*=-.42f;VX[j]*=.96f;}if(fabsf(X[j])>1.225f-r){X[j]=X[j]>0?1.225f-r:-1.225f+r;VX[j]*=-.6f;}}
      }
      for(int j=0;j<nsk;j++){sk[j].x+=sk[j].vx*dt;sk[j].y+=sk[j].vy*dt;sk[j].vx*=1-1.2f*dt;sk[j].vy=sk[j].vy*(1-1.2f*dt)+.5f*dt;}
      int noc=broke&&(fin==3||fin==4||fin==6||fin==7||fin==8),noarm=broke&&fin!=0&&fin!=5;if(broke)spk=0;
      // steer early balls so every press catches something
      if(p>.10&&p<.5&&k<6&&!broke){int in=0;float bd=9;int bi=-1;float ccx[2],ccy[2];for(int m=0;m<npo;m++){ccx[m]=ccy[m]=0;for(int j=0;j<po[m].n;j++){ccx[m]+=po[m].v[j].x/po[m].n;ccy[m]+=po[m].v[j].y/po[m].n;}if((mech==10||mech==11)){float l=sqrtf(ccx[m]*ccx[m]+ccy[m]*ccy[m]);ccx[m]*=.55f/l;ccy[m]*=.55f/l;}}
        int bm=0;for(int j=0;j<N;j++)for(int m=0;m<npo;m++){float d=hypotf(X[j]-ccx[m],Y[j]-ccy[m]);if(d<.17)in++;if(d>=.17&&d<bd){bd=d;bi=j;bm=m;}}
        if(in<1+k/2&&bi>=0){float ux=(ccx[bm]-X[bi])/bd,uy=(ccy[bm]-Y[bi])/bd;VX[bi]+=(ux*sp-VX[bi])*3*dt;VY[bi]+=(uy*sp-VY[bi])*3*dt;}}
      int act=p>=.50&&p<.82;
      if(act&&!enclosed&&!crushed&&!broke){enclosed=1;for(int j=0;j<N;j++){TR[j]=0;for(int m=0;m<npo;m++){float d,a,b;if(inpoly(&po[m],X[j],Y[j],&d,&a,&b))TR[j]=m+1;}}
        tone(t,root*2,.10,0,.06,4);tone(t,root*3.02,.06,0,.05,4);boom(t,.12,90,.05);whoosh(t,.5,.18*T);}
      if(!act)enclosed=0;
      if(enclosed&&!crushed&&p>=.682){crushed=1;int nt=0;for(int j=0;j<N;j++)nt+=TR[j]>0;
        do curc=rnd()*npal;while(curc==lastc);lastc=curc;
        int want=k==K-1?Nmax:(int)(N0*powf(grow,k+1));int sn=cl(want-(N-nt),nt+(nt>0),k==K-1&&mode?MAXB:nt*4+2);int hit=0;static int qc[MAXB];if(!nt)sn=0;if(N-nt+sn>MAXB-1)sn=MAXB-1-(N-nt);
        static float qx[MAXB],qy[MAXB];int qn=0,w=0;for(int m=0;m<npo;m++){}
        for(int j=0;j<N;j++){if(TR[j]){if(GD[j]){hit=1;GD[j]=0;}qc[qn]=C[j];qx[qn]=X[j];qy[qn++]=Y[j];}else{X[w]=X[j];Y[w]=Y[j];VX[w]=VX[j];VY[w]=VY[j];C[w]=C[j];GD[w]=GD[j];w++;}}
        N=w;float rad=((mech==10||mech==11)?.5f:1.05f)*sqrtf((float)sn/npo)*r+r*1.2f;float gx[2]={0},gy[2]={0};
        for(int j=0;j<sn;j++){int e=j<qn&&mode==3?j:(int)(rnd()*qn);float a=rnd()*2*PI,d=sqrtf(rnd());X[N]=qx[e]+rad*d*cosf(a);Y[N]=qy[e]+rad*d*sinf(a);float vv=sp*(.5f+1.1f*d)*(broke?1:1);VX[N]=vv*cosf(a);VY[N]=vv*sinf(a);
          if(bst==1){VX[N]=1.5f*cosf(a);VY[N]=1.5f*sinf(a);}
          else if(bst==2){int na=(mech==10||mech==11)?3:5;float aa=2*PI*floorf(rnd()*na)/na+phi0+k*.4f+(rnd()-.5f)*.16f,v5=.5f+1.4f*rnd();VX[N]=v5*cosf(aa);VY[N]=v5*sinf(aa);}
          else if(bst==3){float v5=.6f+.8f*d;VX[N]=v5*(.55f*cosf(a)-1.2f*sinf(a));VY[N]=v5*(.55f*sinf(a)+1.2f*cosf(a));}
          else if(bst==4){float aa=k*.9f+(rnd()<.5?0:PI)+(rnd()-.5f)*.5f,v5=.7f+1.2f*rnd();VX[N]=v5*cosf(aa);VY[N]=v5*sinf(aa);}
          GD[N]=0;C[N++]=mode==3?qc[e]:curc;}
        if(hit){lives--;if(lives>0)GD[N-1]=1;else outpress=k+1;for(int z=0;z<3;z++)tone(t+.10f*z,note(12-3*z),.22,0,.22,1);}
        memset(TR,0,sizeof TR);if(mode==3){memset(cnt,0,sizeof cnt);for(int j=0;j<N;j++)cnt[C[j]]++;int b=0;for(int j=0;j<npal;j++)if(cnt[j]>cnt[b])b=j;if(lead!=b&&cnt[b]>(lead<0?0:cnt[lead])){lead=b;lastlead=k+1;}}
        nfl=0;if(nt)for(int m=0;m<npo;m++){float x=0,y=0;for(int j=0;j<po[m].n;j++){x+=po[m].v[j].x/po[m].n;y+=po[m].v[j].y/po[m].n;}if((mech==10||mech==11)){float l=hypotf(x,y);x*=.5/l;y*=.5/l;}fl[nfl++]=(Fl){x,y,t,curc};}
        int d=5+k%10;if(k<K){tone(t,note(d),.20,0,.16,1);tone(t,note(d+2),.14,.3,.16,1);tone(t,note(d+4),.12,-.3,.2,1);boom(t,.42,62,.11);}
        if(k==K-1){broke=1;tb=t;nfr=0;for(int j=0;j<ncv;){int L=2+rnd()*5;if(j+L>ncv)L=ncv-j;V a=cv[j],b=cv[j+L];float mx=(a.x+b.x)/2,my=(a.y+b.y)/2;float s0=.6+1.3*rnd();if(nfr<200)fr[nfr++]=(Fr){{a.x-mx,a.y-my},{b.x-mx,b.y-my},mx,my,mx*s0+rnd()*.5-.25,my*s0+rnd()*.5-.25,0,rnd()*16-8};j+=L;}
          for(int j=0;j<N;j++){float l=hypotf(X[j],Y[j])+.05f;ox_[j]=X[j];oy_[j]=Y[j];
            if(fin==2){grp[j]=cl(4-floorf(l*5),0,4);rel[j]=grp[j]*.30f;continue;}
            if(fin==3){grp[j]=(int)(cl((atan2f(Y[j],X[j])+PI)/(2*PI),0,.9999f)*7);if(rnd()<.12)grp[j]=rnd()*7;rel[j]=.85f+grp[j]*.17f;continue;}
            if(fin==4||fin==1)continue;
            if(fin==5){VX[j]=X[j]*.9f+rnd()*.6f-.3f;VY[j]=Y[j]*.5f-.5f*rnd();continue;}
            if(fin==6){rel[j]=.25f+1.7f*rnd();continue;}
            if(fin==7){float A=floorf((atan2f(Y[j],X[j])+PI)/(2*PI)*8+.5f)*2*PI/8+PI,q=.22f+1.25f*rnd();grp[j]=0;ox_[j]=cosf(A);oy_[j]=sinf(A);VX[j]=ox_[j]*q;VY[j]=oy_[j]*q;rel[j]=q;continue;}
            if(fin==8){rel[j]=.12f+l*1.45f+rnd()*.22f;VX[j]*=.3;VY[j]*=.3;continue;}
            float s0=.30f+.95f*rnd();VX[j]+=X[j]/l*s0;VY[j]+=Y[j]/l*s0;}
          for(int j=0;j<7;j++){float A=2*PI*(j+.5f)/7-PI;tg_[j]=(V){.72f*cosf(A)*(j%2?1:.9f),1.2f*sinf(A)};}
          if(fin==4)whoosh(t,2.2,1.0);boom(t,fin==4?.5:.95,44,.5);whoosh(t-.0,.0,.1);for(int j=0;j<70;j++){float u=rnd();tone(t+u*u*1.1f,1700+rnd()*4200,.06f*(1-u*.7f),rnd()*2-1,.03+.05*rnd(),4);}
          float l=0;for(int j=0;j<SR&&(int)(t*SR)+j<AN;j++){float u=(float)j/SR,x=(rnd()*2-1);l+=.35f*(x-l);float a=l*.55f*expf(-u*7);AL[(int)(t*SR)+j]+=a;AR[(int)(t*SR)+j]+=a*.95f;}
          for(int j=0;j<4;j++)tone(t+.02*j,note(5+(int[]){0,2,4,5}[j]),.16,0,.7,1);}
      }
      // grid collisions
      float cs=fmaxf(2.05f*r,.03f),org=broke?-2.6f:-1.2f;int gn=cl((broke?5.2f:2.4f)/cs,1,199);
      if(!noc)for(int it=0;it<(N>300?2:1);it++){memset(head,-1,sizeof(int)*gn*gn);
        #define GI(a) (int)cl(((a)-org)/cs,0,gn-1)
        for(int j=0;j<N;j++){int g=GI(Y[j])*gn+GI(X[j]);nxt[j]=head[g];head[g]=j;}
        for(int j=0;j<N;j++){int gx=GI(X[j]),gy=GI(Y[j]);for(int yy=gy-1<0?0:gy-1;yy<=gy+1&&yy<gn;yy++)for(int xx=gx-1<0?0:gx-1;xx<=gx+1&&xx<gn;xx++)for(int o=head[yy*gn+xx];o>=0;o=nxt[o]){if(o<=j||(TR[j]>0)!=(TR[o]>0))continue;float dx=X[o]-X[j],dy=Y[o]-Y[j],d2=dx*dx+dy*dy;if(d2>=4*r*r||d2<1e-12f)continue;float d=sqrtf(d2),nx=dx/d,ny=dy/d,pen=(2*r-d)*.5f*.8f;if(pen>r*.5f)pen=r*.5f;X[j]-=nx*pen;Y[j]-=ny*pen;X[o]+=nx*pen;Y[o]+=ny*pen;float vn=(VX[o]-VX[j])*nx+(VY[o]-VY[j])*ny;if(vn<0){float J=vn*.97f;VX[j]+=J*nx;VY[j]+=J*ny;VX[o]-=J*nx;VY[o]-=J*ny;if(vn<-.2f)click(X[j],Y[j],-vn*.7f);}}}
      }
      for(int j=0;j<N;j++){
        if(TR[j]){Poly*P=&po[TR[j]-1];float ins=r+BW;for(int it=0;it<3;it++)for(int e=0;e<P->n;e++){V a=P->v[e],b=P->v[(e+1)%P->n];float ex=b.x-a.x,ey=b.y-a.y,l=sqrtf(ex*ex+ey*ey);if(l<1e-6)continue;float nx=ey/l,ny=-ex/l;
              float op=0;for(int z=0;z<P->n;z++){float q=-((P->v[z].x-a.x)*nx+(P->v[z].y-a.y)*ny);if(q>op)op=q;}float in=fminf(ins,op*.33f);
              float d=(X[j]-a.x)*nx+(Y[j]-a.y)*ny+in;if(d>0){X[j]-=nx*d;Y[j]-=ny*d;float vn=VX[j]*nx+VY[j]*ny;if(vn>0){VX[j]-=1.9f*vn*nx;VY[j]-=1.9f*vn*ny;if(vn>.15f)click(X[j],Y[j],vn*.7f);}}}
        }else{
          if(!noarm)for(int e=0;e<ns;e++){Seg*g=&sg[e];float ex=g->b.x-g->a.x,ey=g->b.y-g->a.y,l2=ex*ex+ey*ey;float u=cl(((X[j]-g->a.x)*ex+(Y[j]-g->a.y)*ey)/(l2+1e-9f),0,1);float dx=X[j]-g->a.x-u*ex,dy=Y[j]-g->a.y-u*ey,d2=dx*dx+dy*dy,m=r+g->w;if(d2>=m*m)continue;float d=sqrtf(d2)+1e-6f,nx=dx/d,ny=dy/d;
            X[j]+=nx*(m-d);Y[j]+=ny*(m-d);float wx=lerp(g->a.x-ps[e].a.x,g->b.x-ps[e].b.x,u)/dt,wy=lerp(g->a.y-ps[e].a.y,g->b.y-ps[e].b.y,u)/dt;float vn=(VX[j]-wx)*nx+(VY[j]-wy)*ny;if(vn<0){VX[j]-=1.8f*vn*nx;VY[j]-=1.8f*vn*ny;if(vn<-.12f)click(X[j],Y[j],-vn);}}
          if(act&&!noarm)for(int m=0;m<npo;m++){float d,nx,ny;if(inpoly(&po[m],X[j],Y[j],&d,&nx,&ny)){X[j]+=nx*(r+BW-d);Y[j]+=ny*(r+BW-d);float vn=VX[j]*nx+VY[j]*ny;if(vn<.2f){VX[j]+=nx*(.2f-vn);VY[j]+=ny*(.2f-vn);}}}
        }
        if(!broke)contain(j,r);
        float v2=VX[j]*VX[j]+VY[j]*VY[j],mx=broke?(fin==6||fin==5||fin==4?5.f:3.2f):1.9f;if(v2>mx*mx){float k2=mx/sqrtf(v2);VX[j]*=k2;VY[j]*=k2;}
        if(!broke){float vv=sqrtf(v2)+1e-5f,tg=vv>sp?sp:vv<.3f*sp?.3f*sp:vv;float k2=1+(tg/vv-1)*cl(1.6f*dt,0,1);VX[j]*=k2;VY[j]*=k2;}
      }
      if(broke)for(int j=0;j<nfr;j++){if(fin==5||fin==6)fr[j].vy+=2.2f*dt;if(fin==4&&!st2){fr[j].vx=-fr[j].x*2.2f*u;fr[j].vy=-fr[j].y*2.2f*u;}fr[j].x+=fr[j].vx*dt*tw;fr[j].y+=fr[j].vy*dt*tw;fr[j].an+=fr[j].va*dt*tw;}
    }
    float t=(f+1)/30.f;
    if(still>=0){float q=t-tc;int ok=0;if(getenv("PRE")){for(int z=0;z<9;z++)if(fabsf(t-T*(9.05f+z*.11f))<.017f)ok=1;}else for(int z=0;z<9;z++)if(fabsf(q-(.1f+z*.5f))<.017f)ok=1;if(!ok)continue;}
    memcpy(fb,broke?bg0:bg,sizeof fb);
    for(int j=0;j<nfl;j++){float a=t-fl[j].t,dur=broke?.6f:.32f;if(a>dur)continue;float R=(broke?620:150+N*.06f)*(.5f+.5f*a/dur),g=(1-a/dur)*(broke?.75f:.5f);int x=CX+fl[j].x*S,y=CY+fl[j].y*S,cc=pal[fl[j].c];for(int yy=cl(y-R,0,H-1);yy<cl(y+R,0,H);yy++)for(int xx=cl(x-R,0,W-1);xx<cl(x+R,0,W);xx++){float d=((xx-x)*(xx-x)+(yy-y)*(yy-y))/(R*R);if(d<1){float k=(1-d);k=k*k*g;uint8_t*p=fb[yy][xx];float dz=((xx*7+yy*13)&7)/8.f;p[0]=cl(p[0]+(cc>>16)*k+dz,0,255);p[1]=cl(p[1]+(cc>>8&255)*k+dz,0,255);p[2]=cl(p[2]+(cc&255)*k+dz,0,255);}}}
    float rq=roundf(r*S*5)/5;if(fabsf(rq-sprr)>.05f)mkspr(rq);
    for(int j=0;j<N;j++)if(!(broke&&fin==8&&dead[j]))ball(X[j],Y[j],C[j]);
    for(int j=0;j<nsk;j++){float a=1-(t-sk[j].t)/1.5f;if(a<=0)continue;float x=CX+sk[j].x*S,y=CY+sk[j].y*S,q=1.6f+2.6f*a;int cc=pal[sk[j].c];for(int yy=y-q-1;yy<=y+q+1;yy++)for(int xx=x-q-1;xx<=x+q+1;xx++)if(xx>=0&&yy>=0&&xx<W&&yy<H){float d=q+.5f-hypotf(xx+.5f-x,yy+.5f-y);if(d>0)px(xx,yy,cc>>16,cc>>8&255,cc&255,cl(d,0,1)*cl(a*1.6f,0,1)*256);}}
    if(broke)for(int j=0;j<nfr;j++){float a=cosf(fr[j].an),b=sinf(fr[j].an);V p={fr[j].x+fr[j].a.x*a-fr[j].a.y*b,fr[j].y+fr[j].a.x*b+fr[j].a.y*a},q={fr[j].x+fr[j].b.x*a-fr[j].b.y*b,fr[j].y+fr[j].b.x*b+fr[j].b.y*a};bar(p,q,.0045,1,ringc,1);}
    for(int e=ns-1;e>=0;e--){float al=broke&&fin!=0&&fin!=5?1-(t-tb)*2.8f:1;if(al>0)bar(sg[e].a,sg[e].b,sg[e].w,0,0,al);}
    if(mode){static float disp=3;static float dc[8];float u=broke?t-tb:-1,rv=ss(.55f,.95f,u);int pr=(int)cl(floorf((t-.5f*T)/T)+2,1,K);if(broke)pr=K;
      if(mode==2){for(int j=0;j<N;j++)if(GD[j]){float x=CX+X[j]*S,y=CY+Y[j]*S;glow(x,y,46,0xFFB000,.75f);disc(x,y,17,0xFFC21A,1,0);}}
      blit(0,CX,196,1);blit(1,CX,302,1);
      if(mode==1){disp+=(N-disp)*.22f;if(N-disp<1.5f)disp=N;if(rv<1){num(3,(int)disp,CX,1450,1-rv,0);blit(2,CX,1546,1-rv);}
        if(rv>0){glow(CX,CY,420,0,0);num(14,N,CX,CY,rv,0);blit(37,CX,CY+190,rv);blit(38,CX,1470,rv);}}
      if(mode==2){for(int j=0;j<5;j++)disc(CX+(j-2)*78,1440,26,j<lives?0xFFC21A:0x6b5a2a,1,j>=lives);blit(2,CX,1510,1);
        if(!lives)blit(60+outpress,CX,1590,1);else if(!broke)blit(39+pr,CX,1590,1);
        if(rv>0&&lives)blit(37,CX,CY,rv);if(rv>0&&!lives)blit(38,CX,CY,rv);}
      if(mode==3){memset(cnt,0,sizeof cnt);for(int j=0;j<N;j++)cnt[C[j]]++;int mx=1,wi=0;for(int j=0;j<npal;j++)if(cnt[j]>cnt[wi])wi=j;mx=cnt[wi];
        for(int j=0;j<npal;j++){float y=1408+j*58;dc[j]+=((float)cnt[j]/mx-dc[j])*.2f;V a={(200-CX)/S,(y-CY)/S},b={(200+fmaxf(dc[j]*560,8)-CX)/S,(y-CY)/S};bar(a,b,.036f,1,pal[j],1);disc(160,y,20,pal[j],1,0);num(25,cnt[j],220+dc[j]*560,y,1,1);}
        if(rv>0)blit(81+wi,CX,CY,rv);}
    }
    out(broke?(mode?1-ss(tail-.9f,tail-.1f,t-tb):1-ss(tail-1.6,tail-.15,t-tb)):1);
  }
  memset(cnt,0,sizeof cnt);for(int j=0;j<N;j++)cnt[C[j]]++;fprintf(stderr,"N=%d len=%.1f lives=%d out=%d lead=%d c=%d,%d,%d,%d\n",N,tot,lives,outpress,lastlead,cnt[0],cnt[1],cnt[2],cnt[3]);
  // master: soft limit
  float pk=0;for(int j=0;j<AN;j++){AL[j]=tanhf(AL[j]*1.7f);AR[j]=tanhf(AR[j]*1.7f);pk=fmaxf(pk,fmaxf(fabsf(AL[j]),fabsf(AR[j])));}
  int fo=SR*1.2;FILE*w=fopen(wav,"wb");uint32_t dl=AN*4,h[11]={0x46464952,36+dl,0x45564157,0x20746d66,16,0x00020001,SR,SR*4,0x00100004,0x61746164,dl};fwrite(h,4,11,w);
  int16_t*o=malloc(dl);for(int j=0;j<AN;j++){float g=.8f/pk*32767*(AN-j<fo?(float)(AN-j)/fo:1);o[2*j]=AL[j]*g;o[2*j+1]=AR[j]*g;}fwrite(o,4,AN,w);fclose(w);return 0;}
