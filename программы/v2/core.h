// All reliefs reachable by <=3 stretches inside a W x H box (group per piece = empty or tail, tail lemma), and those
// reachable through reliefs only. Compare the reliefs with exactly 4 distinct heights with the theorem.
#include <bits/stdc++.h>
using namespace std; int W,H; const int N=16;
struct S{ bool c[N][N]; bool v[N][N]; bool h[N][N]; }; // v: glue (x,y)-(x,y+1); h: glue (x,y)-(x+1,y)
bool operator<(const S&a,const S&b){return memcmp(&a,&b,sizeof(S))<0;}
S T(const S&s){S r; memset(&r,0,sizeof r); for(int x=0;x<N;x++)for(int y=0;y<N;y++){r.c[y][x]=s.c[x][y]; r.h[y][x]=s.v[x][y]; r.v[y][x]=s.h[x][y];} return r;}
S F(const S&s,int L){S r; memset(&r,0,sizeof r); for(int x=0;x<=L;x++)for(int y=0;y<N;y++){r.c[L-x][y]=s.c[x][y]; r.v[L-x][y]=s.v[x][y]; if(x<L) r.h[L-x-1][y]=s.h[x][y];} return r;}
int wid(const S&s){int m=0;for(int x=0;x<N;x++)for(int y=0;y<N;y++)if(s.c[x][y])m=max(m,x);return m;}
// horizontal stretch to the right, all groups; limit = max width
template<class Cb> void right(const S&s,int lim,Cb cb){
  int L=wid(s);
  for(int a=0;a<=L;a++){ struct P{int y,l,r;}; vector<P> ps;
    for(int y=0;y<N;y++)for(int x=0;x<=L;x++) if(s.c[x][y]&&(x==0||!s.c[x-1][y]||!s.h[x-1][y])){int e=x; while(s.h[e][y]&&s.c[e+1][y])e++; if(e>=a) ps.push_back({y,max(x,a),e});}
    int n=ps.size(); for(int f=2;f<=lim;f++) for(long m=1;m<(1L<<n);m++){
      bool g[N][N]={}; bool hasA=false,ok=true; int far=0;
      for(int i=0;i<n;i++) if(m>>i&1){ if(ps[i].l==a)hasA=true; far=max(far,a+f*(ps[i].r-a)+f-1); for(int x=ps[i].l;x<=ps[i].r;x++)g[x][ps[i].y]=true;}
      if(!hasA||far>=lim) continue;
      // vertical seams
      for(int x=a+1;x<=L&&ok;x++)for(int y=0;y+1<N;y++) if(s.v[x][y]&&g[x][y]!=g[x][y+1]){ok=false;break;}
      if(!ok) continue;
      S o; memset(&o,0,sizeof o);
      for(int x=0;x<=L;x++)for(int y=0;y<N;y++) if(s.c[x][y]&&!g[x][y]) o.c[x][y]=true;
      for(int x=a;x<=L&&ok;x++)for(int y=0;y<N&&ok;y++) if(g[x][y]) for(int j=0;j<f;j++){int q=a+f*(x-a)+j; if(o.c[q][y]){ok=false;break;} o.c[q][y]=true;}
      if(!ok) continue;
      for(int x=0;x<=L&&ok;x++)for(int y=0;y<N&&ok;y++){ if(!s.c[x][y])continue;
        int p0=g[x][y]?a+f*(x-a):x,p1=g[x][y]?p0+f-1:x; for(int q=p0;q<p1;q++)o.h[q][y]=true;
        if(s.h[x][y]){int q0=g[x+1][y]?a+f*(x+1-a):x+1; if(q0!=p1+1){ if(p0<=q0-1&&q0-1<=p1){} else {ok=false;break;} } o.h[q0-1][y]=true;}
        if(s.v[x][y]){int r0=g[x][y+1]?a+f*(x-a):x,r1=g[x][y+1]?r0+f-1:x; int lo=max(p0,r0),hi=min(p1,r1); if(lo>hi){ok=false;break;} for(int q=lo;q<=hi;q++)o.v[q][y]=true;}}
      if(ok) cb(o);
    }}}
vector<int> hts(const S&s){ vector<int>h; int L=wid(s); int b=N; for(int x=0;x<=L;x++)for(int y=0;y<N;y++)if(s.c[x][y])b=min(b,y);
  for(int x=0;x<=L;x++){int k=0;while(b+k<N&&s.c[x][b+k])k++; int t=0;for(int y=0;y<N;y++)t+=s.c[x][y]; if(!k||t!=k)return {}; h.push_back(k);} return h;}
template<class Cb> void all(const S&s,Cb cb){
  right(s,W,cb); int L=wid(s); right(F(s,L),W,[&](const S&o){cb(F(o,wid(o)));});
  S t=T(s); right(t,H,[&](const S&o){cb(T(o));}); int M=wid(t); right(F(t,M),H,[&](const S&o){cb(T(F(o,wid(o))));}); }
