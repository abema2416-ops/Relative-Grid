// l_rel for all reliefs of width W, heights<=H. States up to depth D-1 by full search; last layer by the one-step lemma:
// up = any column subset from level a; down = whole relief; sideways = row by row with nesting (prunes at once).
#include "core.h"
unordered_set<long> got; int DD;
void rec(const int*h,int w){ if(w!=W)return; long q=0; for(int i=0;i<w;i++){if(h[i]<1||h[i]>H)return; q=q*16+h[i];} got.insert(q); q=0; for(int i=w-1;i>=0;i--)q=q*16+h[i]; got.insert(q);}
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
int main(int c,char**v){W=atoi(v[1]);H=atoi(v[2]);DD=atoi(v[3]);S s;memset(&s,0,sizeof s);s.c[0][0]=true;
 set<S> seen{s}; vector<S> L{s}; map<vector<int>,int> best; best[{1}]=0;
 for(int d=1;d<DD;d++){vector<S> n; for(auto&x:L) all(x,[&](const S&o){ auto h=hts(o); if(h.empty())return; if(seen.insert(o).second){n.push_back(o); if(!best.count(h))best[h]=d;}}); L=n;}
 fprintf(stderr,"states %zu\n",L.size()); for(auto&x:L){vertical(x); sideways(x); sideways(F(x,wid(x)));}
 for(auto&kv:best) if((int)kv.first.size()==W){for(int x:kv.first)printf("%d ",x);printf(": %d\n",kv.second);}
 for(long q:got){vector<int>h; for(int i=W-1;i>=0;i--)h.push_back(q>>(4*i)&15); if(!best.count(h)){for(int x:h)printf("%d ",x);printf(": %d\n",DD);}} }
