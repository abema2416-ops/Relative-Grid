// Быстрая версия: 3D, α с любыми зонами + П3 + П5 (склейки), против правила отрезков.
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

// Fast enumeration of piece steps. For a fixed axis, direction, level a and factor f only the pieces with v >= a matter.
// (1) pieces glued across the axis at a position > a move together (blocks); (2) a piece whose stretched image would leave
// the box or hit a cell at a position < a (such cells never move) cannot be taken; (3) if its image covers a cell of another
// piece at a position >= a, that piece must move too (an implication). Only sets closed under (1) and (3) are tried.
// mode 3: any such set with a starter (a piece with u <= a). mode 2: (A) whole pieces only (u >= a), a starter with u == a;
// (B) end cells of pieces that end at a, each with free room on its line.
static int BL(int ax){ return ax==0?X:ax==1?Y:Z; }
template<class F> static void steps(const St&s,int mode,F&&emit){
  int n=s.n; vector<int> G;
  for(int ax=0;ax<3;ax++){ if(BL(ax)<2) continue; for(int sg=-1;sg<=1;sg+=2){
    vector<Piece> P=piecesOf(s,ax,sg); int np=P.size(); vector<int> pieceOf(n); for(int p=0;p<np;p++) for(int c:P[p].cells) pieceOf[c]=p;
    int mn=INT_MAX; for(int i=0;i<n;i++) mn=min(mn,POS(s,i,ax,sg));
    vector<vector<int>> onLine; { map<int,int> li; for(int p=0;p<np;p++){ if(!li.count(P[p].line)){ li[P[p].line]=onLine.size(); onLine.push_back({}); } onLine[li[P[p].line]].push_back(p);} }
    vector<int> lineOf(np); for(size_t L=0;L<onLine.size();L++) for(int p:onLine[L]) lineOf[p]=L;
    set<int> anchors; for(int i=0;i<n;i++) anchors.insert(POS(s,i,ax,sg));
    for(int a:anchors){
      // blocks
      vector<int> par(np); for(int p=0;p<np;p++) par[p]=p; function<int(int)> fd=[&](int x){ return par[x]==x?x:par[x]=fd(par[x]); };
      for(int e=0;e<s.ng;e++){ int A=s.ga[e],B=s.gb[e]; int pa=POS(s,A,ax,sg), pb=POS(s,B,ax,sg); if(pa!=pb||pa<=a) continue; par[fd(pieceOf[A])]=fd(pieceOf[B]); }
      vector<int> bid(np,-1); vector<vector<int>> blocks; { map<int,int> m; for(int p=0;p<np;p++) if(P[p].v>=a){ int r=fd(p); if(!m.count(r)){ m[r]=blocks.size(); blocks.push_back({}); } bid[p]=m[r]; blocks[bid[p]].push_back(p);} }
      int nb=blocks.size(); if(nb==0||nb>60) continue;
      for(int f=2;f<=BL(ax);f++){
        vector<char> bad(nb,0); vector<u64> imp(nb,0);
        for(int p=0;p<np;p++){ if(P[p].v<a) continue; int b=bid[p]; int st=max(P[p].u,a); int ns=a+f*(st-a), ne=a+f*(P[p].v-a+1)-1;
          if(ne-mn+1>BL(ax)){ bad[b]=1; continue; }
          for(int q:onLine[lineOf[p]]){ if(q==p) continue; // cells of q inside [ns,ne]
            int lo=max(ns,P[q].u), hi=min(ne,P[q].v); if(lo>hi) continue;
            if(lo<a || (P[q].u<a && lo<max(P[q].u,a))) { bad[b]=1; break; }   // a cell that never moves
            if(P[q].v<a){ bad[b]=1; break; }
            imp[b]|=1ULL<<bid[q]; } }
        // closure
        vector<u64> cl(nb); for(int b=0;b<nb;b++){ u64 c=1ULL<<b, prev=0; while(c!=prev){ prev=c; for(int t=0;t<nb;t++) if(c>>t&1) c|=imp[t]; } cl[b]=c; for(int t=0;t<nb;t++) if((c>>t&1)&&bad[t]) bad[b]=1; }
        vector<char> starter(nb,0), whole(nb,1), startEq(nb,0); for(int b=0;b<nb;b++) for(int p:blocks[b]){ if(P[p].u<=a) starter[b]=1; if(P[p].u<a) whole[b]=0; if(P[p].u==a) startEq[b]=1; }
        unordered_set<u64> done;
        auto fire=[&](u64 m){ if(!done.insert(m).second) return; G.clear(); for(int b=0;b<nb;b++) if(m>>b&1) for(int p:blocks[b]){ int st=max(P[p].u,a); for(int c:P[p].cells) if(POS(s,c,ax,sg)>=st) G.push_back(c);} emit(G,ax,sg,f); };
        if(mode==3||mode==2){
          vector<int> cand; for(int b=0;b<nb;b++) if(!bad[b] && (mode==3 || whole[b])) cand.push_back(b);
          // in mode 2 a closure must stay inside whole blocks
          if(mode==2){ vector<int> c2; for(int b:cand){ bool ok=true; for(int t=0;t<nb;t++) if((cl[b]>>t&1)&&!whole[t]) ok=false; if(ok) c2.push_back(b);} cand=c2; }
          int k=cand.size(); if(k>24) continue;
          function<void(int,u64)> rec=[&](int i,u64 m){
            if(i==k){ if(!m) return; bool st=false; for(int b=0;b<nb;b++) if(m>>b&1){ if(mode==3?starter[b]:startEq[b]) st=true; } if(st) fire(m); return; }
            int b=cand[i]; if(m>>b&1){ rec(i+1,m); return; }
            rec(i+1,m); rec(i+1,m|cl[b]); };
          rec(0,0);
        }
        if(mode==2){ // (B): end cells of pieces ending at a (u < a), with no implication
          vector<int> ends; for(int b=0;b<nb;b++) for(int p:blocks[b]) if(P[p].v==a && P[p].u<=a){ // its image [a, a+f-1]
              int ne=a+f-1; bool ok = ne-mn+1<=BL(ax); for(int q:onLine[lineOf[p]]) if(q!=p && !(P[q].v<a+1 || P[q].u>ne)) ok=false; if(ok) ends.push_back(p); }
          int m=ends.size(); if(m<=20) for(u64 sub=1;sub<(1ULL<<m);sub++){ G.clear(); for(int t=0;t<m;t++) if(sub>>t&1){ const Piece&q=P[ends[t]]; for(int c:q.cells) if(POS(s,c,ax,sg)==a) G.push_back(c);} emit(G,ax,sg,f); }
        }
      } } } } }
unordered_map<u64,int> bfs(int mode,int D,long&states){
  unordered_map<u64,int> best; unordered_set<Key,KH> seen; St s0; s0.n=1; s0.x[0]=s0.y[0]=s0.z[0]=0; s0.ng=0; Key k0; finish(s0,k0); seen.insert(k0); best[k0.a]=0;
  vector<St> fr={s0}; states=1;
  for(int d=1;d<=D;d++){ vector<St> nf;
    for(auto&s:fr) steps(s,mode,[&](const vector<int>&G,int ax,int sg,int f){ St o; if(!stretch(s,G,ax,sg,f,o)) return; Key k; if(!finish(o,k)) return; if(!best.count(k.a)) best[k.a]=d; if(d<D && seen.insert(k).second) nf.push_back(o); });
    fr.swap(nf); states+=fr.size(); fprintf(stderr,"mode %d depth %d: frontier %zu shapes %zu\n",mode,d,fr.size(),best.size()); }
  return best; }

// Old conjectures: (lines) c_k(O) <= 2^(l-1) for every axis k; (relief) for reliefs with a base of >= 2 cells, l >= 1 + ceil(log2 D').
// l = l_alpha is computed exactly by the general piece rule (Theorem 9.5) for every shape reachable in <= D steps in the box.
int main(int c,char**v){ X=atoi(v[1]);Y=atoi(v[2]);Z=atoi(v[3]); int D=atoi(v[4]); MD=max(X,max(Y,Z)); STRICT=1;
  long st; auto T=bfs(3,D,st);
  long linesBad=0, reliefs=0, reliefBad=0, linesTight=0; int shown=0;
  int up = Z>1 ? 2 : 1;   // the vertical axis of a relief: z in 3D, y in 2D
  for(auto&[m,l]:T){ if(l<1) continue;
    auto on=[&](int x,int y,int z){ return (m>>(x+X*(y+Y*z)))&1ULL; };
    // c_k for each axis
    for(int k=0;k<(Z>1?3:2);k++){ set<int> vals; int A1=k==0?Y:X, A2=k==2?Y:Z; // the other two coordinates
      for(int p=0;p<(k==0?Y:X);p++) for(int q=0;q<(k==2?Y:Z);q++){ int cnt=0; int L=k==0?X:k==1?Y:Z;
          for(int t=0;t<L;t++){ int x,y,z; if(k==0){x=t;y=p;z=q;} else if(k==1){x=p;y=t;z=q;} else {x=p;y=q;z=t;} if(on(x,y,z)) cnt++; }
          if(cnt) vals.insert(cnt); }
      long cap = 1L<<(l-1); if((long)vals.size()>cap){ linesBad++; if(shown<3){ shown++; printf("lines: c_%d = %zu > 2^(%d-1) for a shape with l = %d\n",k,vals.size(),l,l);} } else if((long)vals.size()==cap) linesTight++; }
    // relief: every vertical line is empty or one run starting at level 0; base = cells at level 0, at least 2 cells
    bool rel=true; int base=0; set<int> H;
    for(int p=0;p<X;p++) for(int q=0;q<(Z>1?Y:1);q++){ int h=0; bool gap=false; int L=Z>1?Z:Y;
        for(int t=0;t<L;t++){ bool o = Z>1? on(p,q,t) : on(p,t,0); if(o){ if(gap){rel=false;} h++; } else gap=true; }
        if(h){ base++; H.insert(h); if(!(Z>1? on(p,q,0) : on(p,0,0))) rel=false; } }
    if(rel && base>=2){ reliefs++; int need=1; while((1<<(need-1))<(int)H.size()) need++; if(l<need){ reliefBad++; if(shown<6){shown++; printf("relief: %zu heights but l = %d\n",H.size(),l);} } }
  }
  printf("%dx%dx%d up to %d: %zu shapes; lines conjecture violated %ld (tight %ld); reliefs %ld, relief bound violated %ld\n",X,Y,Z,D,T.size(),linesBad,linesTight,reliefs,reliefBad);
}
