// 5-bit fields, 128-bit keys: widths and heights up to 15 (N=16 grid). l_rel for all reliefs of width W, heights<=H. States up to depth D-1 by full search; last layer by the one-step lemma:
// up = any column subset from level a; down = whole relief; sideways = row by row with nesting (prunes at once).
#include "core.h"
unordered_set<long> got; int DD;
void rec(const int*h,int w){ if(w!=W)return; long q=0; for(int i=0;i<w;i++){if(h[i]<1||h[i]>H)return; q=q*32+h[i];} got.insert(q); q=0; for(int i=w-1;i>=0;i--)q=q*32+h[i]; got.insert(q);}
void sideways(const S&s){ int L=wid(s); int R=0; while(s.c[0][R])R++; int top=0; for(int x=0;x<=L;x++)for(int y=0;y<N;y++)if(s.c[x][y])top=max(top,y+1);
 for(int a=0;a<=L;a++)for(int f=2;f<=W;f++){ vector<vector<pair<int,int>>> op(top);
  for(int y=0;y<top;y++){ vector<int> tail; int cells=0; for(int x=0;x<=L;x++)if(s.c[x][y]){cells|=1<<x; if(x==0||!s.c[x-1][y]||!s.h[x-1][y]){int e=x;while(e<L&&s.h[e][y]&&s.c[e+1][y])e++; int g=0;for(int z=max(x,a);z<=e;z++)g|=1<<z; if(g)tail.push_back(g);}}
   for(int m=0;m<(1<<tail.size());m++){int g=0;for(size_t i=0;i<tail.size();i++)if(m>>i&1)g|=tail[i]; int r=cells&~g; bool ok=true; for(int x=a;x<=L&&ok;x++)if(g>>x&1)for(int j=0;j<f;j++){int q=a+f*(x-a)+j; if(q>=W||(r>>q&1)){ok=false;break;} r|=1<<q;} if(ok)op[y].push_back({g,r});}}
  int h[N]; function<void(int,int,int,bool,int)> go=[&](int y,int pg,int pr,bool an,int w){ if(y==top){ if(an) rec(h,w); return;}
   for(auto&o:op[y]){ int g=o.first,r=o.second; if(y){ if(r&~pr)continue; bool ok=true; for(int x=a+1;x<=L;x++)if(s.v[x][y-1]&&((g^pg)>>x&1)){ok=false;break;} if(!ok)continue; }
    int sh=0,ww=w; if(!y){ if(r&(r+1))continue; ww=__builtin_popcount(r); if(ww!=W)continue; memset(h,0,sizeof h);} 
    for(int x=0;x<ww;x++)if(r>>x&1)h[x]++; go(y+1,g,r,an||(g>>a&1),ww); for(int x=0;x<ww;x++)if(r>>x&1)h[x]--; }};
  go(0,0,0,false,0);} }
void vertical(const S&s){ auto h=hts(s); int w=h.size(); if(w!=W)return; int M=*max_element(h.begin(),h.end());
 for(int a=0;a<M;a++)for(int f=2;f<=H;f++)for(int m=1;m<(1<<w);m++){ bool ok=true; for(int x=0;x<w&&ok;x++)if(m>>x&1&&(h[x]<=a||a+f*(h[x]-a)>H))ok=false;
  for(int x=0;x+1<w&&ok;x++)if((m>>x^m>>(x+1))&1)for(int y=a+1;y<N;y++)if(s.h[x][y]){ok=false;break;} if(!ok)continue; int g[N];for(int x=0;x<w;x++)g[x]=m>>x&1?a+f*(h[x]-a):h[x]; rec(g,w);}
 for(int k=1;k<=M;k++)for(int f=2;f<=H;f++){int g[N];for(int x=0;x<w;x++)g[x]=f*min(h[x],k)+max(h[x]-k,0); rec(g,w);} }

// apply a horizontal stretch given by row masks; caller guarantees admissibility up to a final check
bool app(const S&s,const int*gm,int a,int f,S&o){ int L=wid(s); memset(&o,0,sizeof o); auto g=[&](int x,int y){return y>=0&&y<N&&(gm[y]>>x&1);};
 for(int x=0;x<=L;x++)for(int y=0;y<N;y++) if(s.c[x][y]&&!g(x,y)) o.c[x][y]=true;
 for(int x=a;x<=L;x++)for(int y=0;y<N;y++) if(g(x,y)) for(int j=0;j<f;j++){int q=a+f*(x-a)+j; if(q>=N||o.c[q][y])return false; o.c[q][y]=true;}
 for(int x=0;x<=L;x++)for(int y=0;y<N;y++){ if(!s.c[x][y])continue; int p0=g(x,y)?a+f*(x-a):x,p1=g(x,y)?p0+f-1:x; for(int q=p0;q<p1;q++)o.h[q][y]=true;
  if(s.h[x][y]){int q0=g(x+1,y)?a+f*(x+1-a):x+1; if(!(q0==p1+1||(p0<=q0-1&&q0-1<=p1)))return false; o.h[q0-1][y]=true;}
  if(s.v[x][y]){int r0=g(x,y+1)?a+f*(x-a):x,r1=g(x,y+1)?r0+f-1:x; int lo=max(p0,r0),hi=min(p1,r1); if(lo>hi)return false; for(int q=lo;q<=hi;q++)o.v[q][y]=true;}}
 return true;}
template<class C> void gside(const S&s,C cb){ int L=wid(s),top=0; for(int x=0;x<=L;x++)for(int y=0;y<N;y++)if(s.c[x][y])top=max(top,y+1);
 for(int a=0;a<=L;a++)for(int f=2;f<=W;f++){ vector<vector<pair<int,int>>> op(top);
  for(int y=0;y<top;y++){ vector<int> tail; int cells=0; for(int x=0;x<=L;x++)if(s.c[x][y]){cells|=1<<x; if(x==0||!s.c[x-1][y]||!s.h[x-1][y]){int e=x;while(e<L&&s.h[e][y]&&s.c[e+1][y])e++; int g=0;for(int z=max(x,a);z<=e;z++)g|=1<<z; if(g)tail.push_back(g);}}
   for(int m=0;m<(1<<tail.size());m++){int g=0;for(size_t i=0;i<tail.size();i++)if(m>>i&1)g|=tail[i]; int r=cells&~g; bool ok=true; for(int x=a;x<=L&&ok;x++)if(g>>x&1)for(int j=0;j<f;j++){int q=a+f*(x-a)+j; if(q>=W||(r>>q&1)){ok=false;break;} r|=1<<q;} if(ok)op[y].push_back({g,r});}}
  int gm[N]={}; function<void(int,int,int,bool)> go=[&](int y,int pg,int pr,bool an){ if(y==top){ if(!an)return; S o; if(app(s,gm,a,f,o)&&!hts(o).empty())cb(o); return;}
   for(auto&o:op[y]){int g=o.first,r=o.second; if(y){ if(r&~pr)continue; bool ok=true; for(int x=a+1;x<=L;x++)if(s.v[x][y-1]&&((g^pg)>>x&1)){ok=false;break;} if(!ok)continue;} else if(r&(r+1))continue; gm[y]=g; go(y+1,g,r,an||(g>>a&1)); } gm[y]=0;};
  go(0,0,0,false);} }
template<class C> void gvert(const S&s,C cb){ auto h=hts(s); int w=h.size(),M=*max_element(h.begin(),h.end()); S t=T(s); S o; int gm[N];
 for(int a=0;a<M;a++)for(int f=2;f<=H;f++)for(int m=1;m<(1<<w);m++){ bool ok=true; memset(gm,0,sizeof gm); for(int x=0;x<w&&ok;x++)if(m>>x&1){ if(h[x]<=a||a+f*(h[x]-a)>H)ok=false; for(int y=a;y<h[x];y++)gm[x]|=1<<y;}
  if(!ok)continue; if(app(t,gm,a,f,o)) cb(T(o)); }
 S tf=F(t,M-1); // downward: whole relief, lowest k rows
 for(int k=1;k<=M;k++)for(int f=2;f<=H;f++){ memset(gm,0,sizeof gm); bool ok=true; for(int x=0;x<w;x++){ if(f*min(h[x],k)+max(h[x]-k,0)>H)ok=false; for(int y=0;y<min(h[x],k);y++)gm[x]|=1<<(M-1-y);} if(!ok)continue; int a=M-k; if(app(tf,gm,a,f,o)) cb(T(F(o,wid(o)))); } }
int HV=0,HH=0; long bnd=0,slit=0,notpre=0,ground=0;
// HV: glue all cracks inside columns; HH: glue all cracks between neighbouring columns
void heal(S&o){ for(int x=0;x<N;x++)for(int y=0;y<N;y++)if(o.c[x][y]){ if(HV&&y+1<N&&o.c[x][y+1])o.v[x][y]=true; if(HH==1&&x+1<N&&o.c[x+1][y])o.h[x][y]=true; }
 // statistics and HH=2: keep only a slit from above (glued rows below the highest glued row are glued)
 for(int x=0;x+1<N;x++){ int t=0,common=0,g=0; for(int y=0;y<N;y++){ if(o.c[x][y]&&o.c[x+1][y])common++; if(o.h[x][y]){t=y+1;g++;} } if(!common)continue; bnd++; if(g<common)slit++; if(g<t)notpre++; if(g==1&&common>1)ground++; if(HH==2)for(int y=0;y<t;y++)o.h[x][y]=true; } }

// compact state: heights (3 bits each) + glued height of every boundary (3 bits each)
typedef unsigned __int128 K; struct KH{size_t operator()(K k)const{unsigned long long a=(unsigned long long)k,b=(unsigned long long)(k>>64); return a*0x9E3779B97F4A7C15ULL^(b+0x632BE59BD9B4E019ULL+(a<<6)+(a>>2));}};
K pack(const S&o,const vector<int>&h){ K q=1; int w=h.size(); for(int x=0;x<w;x++)q=q*32+h[x]; for(int x=0;x+1<w;x++){int t=0;for(int y=0;y<h[x];y++)if(o.h[x][y])t=y+1; q=q*32+t;} return q*32+w; }
void unpack(K q,S&o){ memset(&o,0,sizeof o); int w=q&31; q>>=5; int g[16]={},h[16]; for(int x=w-2;x>=0;x--){g[x]=q&31;q>>=5;} for(int x=w-1;x>=0;x--){h[x]=q&31;q>>=5;}
 for(int x=0;x<w;x++)for(int y=0;y<h[x];y++){o.c[x][y]=true; if(y+1<h[x])o.v[x][y]=true; if(y<g[x])o.h[x][y]=true;} }
int main(int c,char**v){W=atoi(v[1]);H=atoi(v[2]);DD=atoi(v[3]); HV=1;HH=2; S s; memset(&s,0,sizeof s); s.c[0][0]=true;
 unordered_set<K,KH> seen; vector<K> L{pack(s,{1})}; seen.insert(L[0]); map<vector<int>,int> best; best[{1}]=0;
 for(int d=1;d<DD;d++){ vector<K> n; for(K q:L){ S x; unpack(q,x); auto cb=[&](const S&o){auto h=hts(o); if(h.empty()||(int)h.size()>W)return; for(int z:h)if(z>H)return; K k=pack(o,h); if(seen.insert(k).second){n.push_back(k); if((int)h.size()==W&&!best.count(h))best[h]=d;}};
   gside(x,cb); gside(F(x,wid(x)),[&](const S&o){cb(F(o,wid(o)));}); gvert(x,cb);} L.swap(n); fprintf(stderr,"d %d: %zu\n",d,L.size()); }
 { unordered_set<K,KH> e; seen.swap(e); } size_t i=0; for(K q:L){ S x; unpack(q,x); vertical(x); sideways(x); sideways(F(x,wid(x))); if(++i%500000==0)fprintf(stderr,"%zu\n",i);}
 for(auto&kv:best) if((int)kv.first.size()==W){for(int x:kv.first)printf("%d ",x);printf(": %d\n",kv.second);}
 for(long q:got){vector<int>h; for(int i=W-1;i>=0;i--)h.push_back(q>>(5*i)&31); if(!best.count(h)){for(int x:h)printf("%d ",x);printf(": %d\n",DD);}} }
