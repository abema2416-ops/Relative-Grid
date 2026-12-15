// 0-1 BFS: stretches (cost 0) + glue one pair (cost 1), 2D box W x H.
// Compare min glue cost with d = pieces - |O| + |S| - q.
#include <bits/stdc++.h>
using namespace std;
int W,H; int NE; // edges: horizontal idx y*(W-1)+x  for (x,y)-(x+1,y); vertical: HE + y*W+x for (x,y)-(x,y+1)
int HE;
inline int cid(int x,int y){return y*W+x;}
inline int hedge(int x,int y){return y*(W-1)+x;}
inline int vedge(int x,int y){return HE+y*W+x;}
typedef unsigned long long u64;
struct St{u64 c; u64 g; bool operator==(const St&o)const{return c==o.c&&g==o.g;}};
struct Hs{size_t operator()(const St&s)const{return s.c*1000003ULL^ (s.g*0x9E3779B97F4A7C15ULL);}};
// reflect along x
St reflX(St s){St r{0,0};for(int y=0;y<H;y++)for(int x=0;x<W;x++){if(s.c>>cid(x,y)&1)r.c|=1ULL<<cid(W-1-x,y);}
 for(int y=0;y<H;y++)for(int x=0;x+1<W;x++) if(s.g>>hedge(x,y)&1) r.g|=1ULL<<hedge(W-2-x,y);
 for(int y=0;y+1<H;y++)for(int x=0;x<W;x++) if(s.g>>vedge(x,y)&1) r.g|=1ULL<<vedge(W-1-x,y);
 return r;}
// transpose (only if W==H)
St transp(St s){St r{0,0};for(int y=0;y<H;y++)for(int x=0;x<W;x++){if(s.c>>cid(x,y)&1)r.c|=1ULL<<cid(y,x);}
 for(int y=0;y<H;y++)for(int x=0;x+1<W;x++) if(s.g>>hedge(x,y)&1) r.g|=1ULL<<vedge(y,x);
 for(int y=0;y+1<H;y++)for(int x=0;x<W;x++) if(s.g>>vedge(x,y)&1) r.g|=1ULL<<hedge(y,x);
 return r;}
// stretch along +x, group G (cell mask subset), factor f. returns ok.
bool stretchX(const St&s,u64 G,int f,St&out){
 int a=99; for(int i=0;i<W*H;i++) if(G>>i&1) a=min(a,i%W);
 // images
 vector<vector<pair<int,int>>> img(W*H); // list of cells (x,y)
 u64 newc=s.c & ~G;
 for(int i=0;i<W*H;i++) if(s.c>>i&1){int x=i%W,y=i/W;
   if(G>>i&1){int t=x-a; for(int j=0;j<f;j++){int nx=a+f*t+j; if(nx>=W) return false; int id=cid(nx,y); if(newc>>id&1) return false; newc|=1ULL<<id; img[i].push_back({nx,y});}}
   else img[i].push_back({x,y});}
 // check images don't overlap each other among G: guaranteed. P3 checked vs O\G above (newc includes O\G first, but G-images could hit O\G: checked since newc init with O\G). 
 u64 ng=0;
 for(int i=0;i<W*H;i++) if(G>>i&1){int y=i/W; auto&v=img[i]; for(size_t j=0;j+1<v.size();j++) ng|=1ULL<<hedge(v[j].first,y);}
 auto T=[&](double u){return a+f*(u-a);};
 // old glues
 for(int y=0;y<H;y++)for(int x=0;x+1<W;x++) if(s.g>>hedge(x,y)&1){
   int c1=cid(x,y),c2=cid(x+1,y); bool m=(G>>c1&1)||(G>>c2&1);
   double L = m? T(x+1): x+1; // face: vertical line x=L, y in [y,y+1]
   bool any=false;
   for(auto p:img[c1])for(auto q:img[c2]){ // face neighbors horizontally with shared face at L
     if(p.second==q.second && q.first==p.first+1 && fabs(p.first+1-L)<1e-9){ng|=1ULL<<hedge(p.first,y);any=true;}
     if(p.second==q.second && p.first==q.first+1 && fabs(q.first+1-L)<1e-9){ng|=1ULL<<hedge(q.first,y);any=true;}
   }
   if(!any) return false; }
 for(int y=0;y+1<H;y++)for(int x=0;x<W;x++) if(s.g>>vedge(x,y)&1){
   int c1=cid(x,y),c2=cid(x,y+1); bool m=(G>>c1&1)||(G>>c2&1);
   double lo= m?T(x):x, hi= m?T(x+1):x+1;
   bool any=false;
   for(auto p:img[c1])for(auto q:img[c2]) if(p.first==q.first && q.second==p.second+1 && p.first>=lo-1e-9 && p.first+1<=hi+1e-9){ng|=1ULL<<vedge(p.first,p.second);any=true;}
   if(!any) return false; }
 out={newc,ng}; return true;}
int popc(u64 x){return __builtin_popcountll(x);}
int qcount(const St&s){int q=0; for(int y=0;y+1<H;y++)for(int x=0;x+1<W;x++){ if((s.g>>hedge(x,y)&1)&&(s.g>>hedge(x,y+1)&1)&&(s.g>>vedge(x,y)&1)&&(s.g>>vedge(x+1,y)&1)) q++;} return q;}
int main(int argc,char**argv){W=atoi(argv[1]);H=atoi(argv[2]); HE=(W-1)*H; NE=HE+W*(H-1);
 if(W*H>64||NE>64){puts("too big");return 0;}
 unordered_map<St,int,Hs> dist; deque<St> dq; 
 // start: single cell anywhere (shape class) — use every position, BFS covers all
 for(int i=0;i<W*H;i++){St s{1ULL<<i,0}; dist[s]=0; dq.push_back(s);}
 while(!dq.empty()){St s=dq.front();dq.pop_front(); int d0=dist[s];
   // gather successors
   vector<pair<St,int>> nb;
   // glue
   for(int y=0;y<H;y++)for(int x=0;x+1<W;x++){int e=hedge(x,y); if((s.c>>cid(x,y)&1)&&(s.c>>cid(x+1,y)&1)&&!(s.g>>e&1)) nb.push_back({{s.c,s.g|1ULL<<e},1});}
   for(int y=0;y+1<H;y++)for(int x=0;x<W;x++){int e=vedge(x,y); if((s.c>>cid(x,y)&1)&&(s.c>>cid(x,y+1)&1)&&!(s.g>>e&1)) nb.push_back({{s.c,s.g|1ULL<<e},1});}
   // stretches: 4 orientations via transforms
   for(int o=0;o<4;o++){
     if(o>=2 && W!=H) continue; // need transpose; for W!=H handle y-stretch separately below
     St b=s; if(o&2) b=transp(b); if(o&1) b=reflX(b);
     // pieces along x: maximal runs glued horizontally
     vector<array<int,3>> pcs; // y,u,v
     for(int y=0;y<H;y++){int x=0; while(x<W){ if(!(b.c>>cid(x,y)&1)){x++;continue;} int u=x; while(x+1<W && (b.c>>cid(x+1,y)&1) && (b.g>>hedge(x,y)&1)) x++; pcs.push_back({y,u,x}); x++;}}
     int P=pcs.size();
     for(int a=0;a<W;a++){
       vector<int> idx; for(int k=0;k<P;k++) if(pcs[k][2]>=a) idx.push_back(k);
       int m=idx.size();
       for(int mask=1;mask<(1<<m);mask++){
         bool hasA=false; u64 G=0;
         for(int t=0;t<m;t++) if(mask>>t&1){auto&p=pcs[idx[t]]; if(p[1]<=a) hasA=true; for(int x=max(p[1],a);x<=p[2];x++) G|=1ULL<<cid(x,p[0]);}
         if(!hasA) continue;
         for(int f=2;f<=W;f++){St r; if(stretchX(b,G,f,r)){ if(o&1) r=reflX(r); if(o&2) r=transp(r); nb.push_back({r,0});}}
       }
     }
   }
   for(auto&p:nb){auto it=dist.find(p.first); int nd=d0+p.second; if(it==dist.end()||it->second>nd){dist[p.first]=nd; if(p.second==0) dq.push_front(p.first); else dq.push_back(p.first);}}
 }
 long tot=0,bad=0,qpos=0; map<pair<int,int>,long> hist;
 for(auto&kv:dist){const St&s=kv.first; int q=qcount(s); int d=1-popc(s.c)+popc(s.g)-q; tot++; if(q>0)qpos++; hist[{q,kv.second-d}]++; if(kv.second!=d){bad++; if(bad<=5){printf("q=%d d=%d cost=%d\n",q,d,kv.second); for(int y=H-1;y>=0;y--){for(int x=0;x<W;x++)putchar(s.c>>cid(x,y)&1?'#':'.');putchar('\n');} printf("glue %llx\n",s.g);}}}
 printf("states %ld, q>0: %ld, cost!=d: %ld\n",tot,qpos,bad);
 for(auto&h:hist) printf(" q=%d cost-d=%d : %ld\n",h.first.first,h.first.second,h.second);
}
