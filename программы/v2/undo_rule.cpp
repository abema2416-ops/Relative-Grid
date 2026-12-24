// "Undo rule": relief-only recursion, no fitted numbers. With argument 4 the reliefs with l<=3 are read from stdin; then
//   l(h) = 1 + min l(p) over fully glued reliefs p that turn into h by ONE admissible stretch (cracks are ignored).
// All widths <=W, heights <=H; output for width W. Every value is an upper bound on l_rel. Without argument 4 starts from one cell.
#include "core.h"
#include <cstdio>
#include <unordered_map>
unordered_map<long,int> D; vector<long> nx; int cur;
long key(const int*h,int w){long q=1;for(int i=0;i<w;i++)q=q*8+h[i];return q;}
void rec(const int*h,int w){ if(w<1||w>W)return; for(int i=0;i<w;i++)if(h[i]<1||h[i]>H)return; int g[16];for(int i=0;i<w;i++)g[i]=h[w-1-i];
 for(const int*p:{h,(const int*)g}){long q=key(p,w); if(D.emplace(q,cur).second)nx.push_back(q);} }
void vert(const vector<int>&h){ int w=h.size(),M=*max_element(h.begin(),h.end()); int g[16];
 for(int a=0;a<M;a++)for(int f=2;a+f<=H;f++)for(int m=1;m<(1<<w);m++){ bool ok=true;
  for(int x=0;x<w&&ok;x++)if(m>>x&1&&(h[x]<=a||a+f*(h[x]-a)>H))ok=false;
  for(int x=0;x+1<w&&ok;x++)if((m>>x^m>>(x+1))&1&&min(h[x],h[x+1])>a+1)ok=false;
  if(!ok)continue; for(int x=0;x<w;x++)g[x]=m>>x&1?a+f*(h[x]-a):h[x]; rec(g,w);}
 for(int k=1;k<=M;k++)for(int f=2;f<=H;f++){for(int x=0;x<w;x++)g[x]=f*min(h[x],k)+max(h[x]-k,0); rec(g,w);} }
void side(const vector<int>&h){ int L=h.size(),top=*max_element(h.begin(),h.end());
 for(int a=0;a<L;a++)for(int f=2;f<=W;f++){ vector<vector<pair<int,int>>> op(top);
  for(int y=0;y<top;y++){ vector<int> tail;int cells=0; for(int x=0;x<L;x++)if(h[x]>y){cells|=1<<x; if(x==0||h[x-1]<=y){int e=x;while(e+1<L&&h[e+1]>y)e++; int g=0;for(int z=max(x,a);z<=e;z++)g|=1<<z; if(g)tail.push_back(g);}}
   for(int m=0;m<(1<<tail.size());m++){int g=0;for(size_t i=0;i<tail.size();i++)if(m>>i&1)g|=tail[i]; int r=cells&~g;bool ok=true; for(int x=a;x<L&&ok;x++)if(g>>x&1)for(int j=0;j<f;j++){int q=a+f*(x-a)+j;if(q>=W||(r>>q&1)){ok=false;break;}r|=1<<q;} if(ok)op[y].push_back({g,r});}
   if(op[y].empty())break; }
  int b[16]; function<void(int,int,int,bool,int)> go=[&](int y,int pg,int pr,bool an,int w){ if(y==top){if(an)rec(b,w);return;}
   for(auto&o:op[y]){int g=o.first,r=o.second; int ww=w; if(y){ if(r&~pr)continue; bool ok=true; for(int x=a+1;x<L;x++)if(h[x]>y&&((g^pg)>>x&1)){ok=false;break;} if(!ok)continue;}
    else {if(r&(r+1))continue; ww=__builtin_popcount(r); memset(b,0,sizeof b);}
    for(int x=0;x<ww;x++)if(r>>x&1)b[x]++; go(y+1,g,r,an||(g>>a&1),ww); for(int x=0;x<ww;x++)if(r>>x&1)b[x]--; }};
  go(0,0,0,false,0);} }
int main(int c,char**v){W=atoi(v[1]);H=atoi(v[2]);int DD=atoi(v[3]); bool seed=c>4; vector<long> L;
 if(seed){ int w,l; while(scanf("%d %d",&w,&l)==2){int h[16];for(int i=0;i<w;i++)scanf("%d",h+i); long q=key(h,w); D[q]=l; if(l==3)L.push_back(q);} cur=4; }
 else { int o=1; D[key(&o,1)]=0; L={key(&o,1)}; cur=1; }
 for(;cur<=DD&&!L.empty();cur++){ nx.clear(); for(long q:L){vector<int>h; while(q>1){h.push_back(q&7);q>>=3;} reverse(h.begin(),h.end()); vert(h); side(h);} fprintf(stderr,"l=%d: %zu\n",cur,nx.size()); L=nx; }
 for(auto&kv:D){long q=kv.first;vector<int>h;while(q>1){h.push_back(q&7);q>>=3;} if((int)h.size()!=W)continue; for(int i=W-1;i>=0;i--)printf("%d ",h[i]); printf(": %d\n",kv.second);} }
