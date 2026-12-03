// Общее правило кусков со сдвигом (основной текст 2.3, §9.1). Растяжения с любыми зонами, П3 и точное П5 (склейка вдоль оси
// переходит через образ общей грани; флаг STRICT=0 — прежняя запись П5, где клетка могла «перепрыгнуть» соседа).
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
int X,Y,Z,MAXD,MD,NC; int STRICT=1;
struct Key{u64 a,b,c,d; bool operator==(const Key&o)const{return a==o.a&&b==o.b&&c==o.c&&d==o.d;}};
struct KH{size_t operator()(const Key&k)const{return k.a*0x9E3779B97F4A7C15ULL ^ (k.b+0x632BE59BD9B4E019ULL)*31 ^ k.c*1000003 ^ k.d*7919;}};
struct St{ int n; int x[64],y[64],z[64]; int ng; short ga[200],gb[200]; };
inline int cid(int x,int y,int z){return x+X*(y+Y*z);}
// нормализация, проверка размера, ключ
bool finish(St&s, Key&k){
  int mnx=1e9,mny=1e9,mnz=1e9,mxx=-1e9,mxy=-1e9,mxz=-1e9;
  for(int i=0;i<s.n;i++){mnx=min(mnx,s.x[i]);mny=min(mny,s.y[i]);mnz=min(mnz,s.z[i]);mxx=max(mxx,s.x[i]);mxy=max(mxy,s.y[i]);mxz=max(mxz,s.z[i]);}
  if(mxx-mnx+1>X||mxy-mny+1>Y||mxz-mnz+1>Z) return false;
  u64 m=0; for(int i=0;i<s.n;i++){s.x[i]-=mnx;s.y[i]-=mny;s.z[i]-=mnz; m|=1ULL<<cid(s.x[i],s.y[i],s.z[i]);}
  k={m,0,0,0};
  for(int e=0;e<s.ng;e++){ int A=s.ga[e],B=s.gb[e];
    int ax=s.x[A],ay=s.y[A],az=s.z[A],bx=s.x[B],by=s.y[B],bz=s.z[B];
    if(ax+ay+az>bx+by+bz){swap(ax,bx);swap(ay,by);swap(az,bz);}
    int dir= bx!=ax?0:(by!=ay?1:2); int idx=cid(ax,ay,az)*3+dir;
    if(idx<64) k.b|=1ULL<<idx; else if(idx<128) k.c|=1ULL<<(idx-64); else k.d|=1ULL<<(idx-128); }
  return true; }
static int occ[40][40][40]; static int stamp=0;
const int OFF=12;
bool stretch(const St&s,const vector<int>&G,int ax,int sg,int f,St&o){
  stamp++; static int inG[64]; static int gs=0; gs++;
  for(int i:G) inG[i]=gs;
  int a=INT_MAX; for(int i:G){int c= ax==0?s.x[i]:ax==1?s.y[i]:s.z[i]; a=min(a,sg*c);}
  for(int i=0;i<s.n;i++) if(inG[i]!=gs) occ[s.x[i]+OFF][s.y[i]+OFF][s.z[i]+OFF]=stamp;
  o.n=0; static int first[64]; int cnt[64];
  for(int i=0;i<s.n;i++) if(inG[i]!=gs){ first[i]=o.n; cnt[i]=1; o.x[o.n]=s.x[i];o.y[o.n]=s.y[i];o.z[o.n]=s.z[i];o.n++; }
  o.ng=0;
  for(int i:G){ int c= ax==0?s.x[i]:ax==1?s.y[i]:s.z[i]; int t=sg*c-a; first[i]=o.n; cnt[i]=f;
    for(int j=0;j<f;j++){ int p=sg*(a+f*t+j); int nx=s.x[i],ny=s.y[i],nz=s.z[i]; if(ax==0)nx=p; else if(ax==1)ny=p; else nz=p;
      if(nx+OFF<0||ny+OFF<0||nz+OFF<0||nx+OFF>=40||ny+OFF>=40||nz+OFF>=40) return false;
      if(occ[nx+OFF][ny+OFF][nz+OFF]==stamp) return false;
      if(o.n>=64) return false; o.x[o.n]=nx;o.y[o.n]=ny;o.z[o.n]=nz;
      if(j>0){ if(o.ng>=200) return false; o.ga[o.ng]=o.n-1; o.gb[o.ng]=o.n; o.ng++; }
      o.n++; } }
  for(int e=0;e<s.ng;e++){ int A=s.ga[e],B=s.gb[e]; bool ok=false;
    int cA= ax==0?s.x[A]:ax==1?s.y[A]:s.z[A], cB= ax==0?s.x[B]:ax==1?s.y[B]:s.z[B];
    if(STRICT && cA!=cB){ // a glue along the axis (rule P5): the plane between them goes to the plane T(F), so the last image of the
      // earlier cell must touch the first image of the later one; the order along the axis is kept
      int E= sg*cA<sg*cB?A:B, Lc= E==A?B:A; int ue=first[E]+cnt[E]-1, wl=first[Lc];
      int pe= ax==0?o.x[ue]:ax==1?o.y[ue]:o.z[ue], pl= ax==0?o.x[wl]:ax==1?o.y[wl]:o.z[wl];
      if(sg*pl!=sg*pe+1) return false; if(o.ng>=200) return false; o.ga[o.ng]=ue; o.gb[o.ng]=wl; o.ng++; continue; }
    for(int u=first[A];u<first[A]+cnt[A];u++) for(int w=first[B];w<first[B]+cnt[B];w++){
      if(abs(o.x[u]-o.x[w])+abs(o.y[u]-o.y[w])+abs(o.z[u]-o.z[w])==1){ if(o.ng>=200) return false; o.ga[o.ng]=u;o.gb[o.ng]=w;o.ng++; ok=true; } }
    if(!ok) return false; }
  // убрать повторы склеек
  vector<pair<int,int>> v; for(int e=0;e<o.ng;e++) v.push_back({min(o.ga[e],o.gb[e]),max(o.ga[e],o.gb[e])}); sort(v.begin(),v.end()); v.erase(unique(v.begin(),v.end()),v.end());
  o.ng=v.size(); for(int e=0;e<o.ng;e++){o.ga[e]=v[e].first;o.gb[e]=v[e].second;}
  return true; }

// mode 0: all zones (alpha). 1: old rule on pieces (multiply pieces with a common start; extend end cells with a common end).
// 2: old rule + shift (whole pieces, starts may differ: the first start is the anchor). 3: general piece step (any mix, one anchor).
struct Piece{int line; int u,v; vector<int> cells;}; // cells in oriented order
static vector<Piece> piecesOf(const St&s,int ax,int sg){
  set<pair<int,int>> glue; for(int e=0;e<s.ng;e++){ glue.insert({s.ga[e],s.gb[e]}); glue.insert({s.gb[e],s.ga[e]}); }
  map<pair<int,int>,vector<pair<int,int>>> L;
  for(int i=0;i<s.n;i++){ int c[3]={s.x[i],s.y[i],s.z[i]}; L[{c[(ax+1)%3],c[(ax+2)%3]}].push_back({sg*c[ax],i}); }
  vector<Piece> P; int li=0;
  for(auto&kv:L){ auto&v=kv.second; sort(v.begin(),v.end()); Piece cur{li,v[0].first,v[0].first,{v[0].second}};
    for(size_t j=1;j<v.size();j++){ bool join = v[j].first==v[j-1].first+1 && glue.count({v[j].second,v[j-1].second});
      if(!join){ P.push_back(cur); cur=Piece{li,v[j].first,v[j].first,{}}; }
      cur.cells.push_back(v[j].second); cur.v=v[j].first; }
    P.push_back(cur); li++; }
  return P; }
static int POS(const St&s,int i,int ax,int sg){ return sg*(ax==0?s.x[i]:ax==1?s.y[i]:s.z[i]); }
unordered_map<u64,int> run(int mode){
  unordered_map<u64,int> best; unordered_set<Key,KH> seen; St s0; s0.n=1; s0.x[0]=s0.y[0]=s0.z[0]=0; s0.ng=0; Key k0; finish(s0,k0); seen.insert(k0); best[k0.a]=0;
  vector<St> fr={s0}; vector<int> G; G.reserve(64);
  for(int d=1;d<=MAXD;d++){ vector<St> nf; long tried=0;
    for(auto&s:fr){ int n=s.n;
      for(int ax=0;ax<3;ax++) for(int sg=-1;sg<=1;sg+=2){
        auto tryZone=[&](const vector<int>&Gz){ for(int f=2;f<=MD;f++){ St o; tried++; if(!stretch(s,Gz,ax,sg,f,o)) continue; Key k; if(!finish(o,k)) continue; if(d==MAXD){ if(!best.count(k.a)) best[k.a]=d; } else if(seen.insert(k).second){ nf.push_back(o); if(!best.count(k.a)) best[k.a]=d; } } };
        if(mode==0){ if(n>18) continue; for(u64 sub=1;sub<(1ULL<<n);sub++){ G.clear(); for(int i=0;i<n;i++) if(sub>>i&1) G.push_back(i); tryZone(G);} continue; }
        vector<Piece> P=piecesOf(s,ax,sg);
        set<int> anchors; for(int i=0;i<n;i++) anchors.insert(POS(s,i,ax,sg));
        for(int a:anchors){
          vector<int> el0; for(int p=0;p<(int)P.size();p++) if(P[p].v>=a) el0.push_back(p);
          // pieces glued across the axis at a position beyond the anchor must be taken together (rule P5), so the choice is
          // made between blocks of such pieces; other choices are rejected by P5 anyway, so the result is the same, only faster
          vector<int> pieceOf(n,-1); for(int p=0;p<(int)P.size();p++) for(int cc:P[p].cells) pieceOf[cc]=p;
          vector<int> par(P.size()); for(size_t p=0;p<P.size();p++) par[p]=p;
          function<int(int)> fd=[&](int x){ return par[x]==x?x:par[x]=fd(par[x]); };
          for(int e=0;e<s.ng;e++){ int A=s.ga[e],B=s.gb[e]; int pa=POS(s,A,ax,sg), pb=POS(s,B,ax,sg); if(pa!=pb||pa<=a) continue; par[fd(pieceOf[A])]=fd(pieceOf[B]); }
          map<int,vector<int>> blk; for(int p:el0) blk[fd(p)].push_back(p);
          vector<vector<int>> blocks; for(auto&kv:blk) blocks.push_back(kv.second);
          int k=blocks.size(); if(k>22) continue;
          for(u64 sub=1;sub<(1ULL<<k);sub++){
            bool starter=false, ok=true; int kinds=0; // 1 multiply (u==a), 2 extend (u<a), 4 shift (u>a)
            G.clear(); vector<int> chosen; for(int t=0;t<k;t++) if(sub>>t&1) for(int p:blocks[t]) chosen.push_back(p);
            for(int p:chosen){ const Piece&q=P[p]; int kind = q.u==a?1:(q.u<a?2:4); kinds|=kind; if(q.u<=a) starter=true;
              for(int c:q.cells) if(POS(s,c,ax,sg)>=max(a,q.u)) G.push_back(c); }
            if(!starter) continue;
            if(mode==1){ // only multiply with a common start (all u==a), or extend the end cells with a common end (u<=a, v==a for all)
              bool mult = kinds==1; bool ext=true; for(int p:chosen){ const Piece&q=P[p]; if(!(q.u<=a && q.v==a)) ext=false; }
              if(!mult && !ext) ok=false; }
            if(mode==2){ bool whole = (kinds&2)==0; bool ext=true; for(int p:chosen){ const Piece&q=P[p]; if(!(q.u<=a && q.v==a)) ext=false; }
              if(!whole && !ext) ok=false; }
            if(ok) tryZone(G); } } } }
    fr.swap(nf); fprintf(stderr,"mode %d: depth %d, states %zu, shapes %zu, tried %ld\n",mode,d,fr.size(),best.size(),tried); }
  return best; }

// Direct check of the tail lemma: for every state reached by stretches (all zones), every axis, direction, factor and zone,
// if the stretch is admissible (P3 and P5), then in every piece along the axis the group is empty or exactly the tail
// from max(u, a) to v. Also counts how many admissible stretches there are and how many distinct zones were tried.
int main(int c,char**v){ X=atoi(v[1]);Y=atoi(v[2]);Z=atoi(v[3]);MAXD=atoi(v[4]); MD=max(X,max(Y,Z)); if(c>5) STRICT=atoi(v[5]);
  unordered_set<Key,KH> seen; St s0; s0.n=1; s0.x[0]=s0.y[0]=s0.z[0]=0; s0.ng=0; Key k0; finish(s0,k0); seen.insert(k0);
  vector<St> fr={s0}; long legal=0, bad=0, states=0; vector<int> G;
  for(int d=1;d<=MAXD;d++){ vector<St> nf;
    for(auto&s:fr){ states++; int n=s.n; if(n>18) continue;
      for(int ax=0;ax<3;ax++) for(int sg=-1;sg<=1;sg+=2){ vector<Piece> P=piecesOf(s,ax,sg); vector<int> pieceOf(n); for(int p=0;p<(int)P.size();p++) for(int cc:P[p].cells) pieceOf[cc]=p;
        for(u64 sub=1;sub<(1ULL<<n);sub++){ G.clear(); for(int i=0;i<n;i++) if(sub>>i&1) G.push_back(i);
          int a=INT_MAX; for(int i:G) a=min(a,POS(s,i,ax,sg));
          for(int f=2;f<=MD;f++){ St o; if(!stretch(s,G,ax,sg,f,o)) continue; legal++;
            // tail property
            bool okT=true; for(size_t p=0;p<P.size()&&okT;p++){ int inG=0; for(int cc:P[p].cells) if(sub>>cc&1) inG++; if(!inG) continue;
              int st=max(P[p].u,a); for(int cc:P[p].cells){ bool want=POS(s,cc,ax,sg)>=st; if(want!=(bool)(sub>>cc&1)) okT=false; } }
            if(!okT){ bad++; if(bad<=3){ fprintf(stderr,"violation: axis %d dir %d f %d a %d cells:",ax,sg,f,a); for(int i=0;i<n;i++) fprintf(stderr," (%d,%d,%d)%s",s.x[i],s.y[i],s.z[i],(sub>>i&1)?"*":""); fprintf(stderr,"\n"); } }
            if(d<MAXD){ Key k; if(finish(o,k) && seen.insert(k).second) nf.push_back(o); } } } } }
    fr.swap(nf); }
  printf("%dx%dx%d, chains up to %d, strict %d: states %ld, admissible stretches %ld, tail lemma violated %ld\n",X,Y,Z,MAXD,STRICT,states,legal,bad); }
