// Кратчайшая цепочка общих шагов до фигуры и сверка двух способов перечислять шаги (А), (Б).
// Запуск: ./chain X Y D "ряд/ряд/…" (ряды сверху вниз, # — клетка). Пример: ./chain 4 5 4 ".#../.###/.#.#/###./###."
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

// old mode-2 successors (all subsets, filtered) for comparison
template<class F> static void oldMode2(const St&s,F&&emit){
  int n=s.n; vector<int> G;
  for(int ax=0;ax<3;ax++) for(int sg=-1;sg<=1;sg+=2){
    vector<Piece> P=piecesOf(s,ax,sg); set<int> anchors; for(int i=0;i<n;i++) anchors.insert(POS(s,i,ax,sg));
    for(int a:anchors){ vector<int> el; for(int p=0;p<(int)P.size();p++) if(P[p].v>=a) el.push_back(p); int k=el.size(); if(k>16) continue;
      for(u64 sub=1;sub<(1ULL<<k);sub++){ bool starter=false; int kinds=0; G.clear(); bool ext=true;
        for(int t=0;t<k;t++) if(sub>>t&1){ const Piece&q=P[el[t]]; int kind=q.u==a?1:(q.u<a?2:4); kinds|=kind; if(q.u<=a) starter=true; if(!(q.u<=a&&q.v==a)) ext=false; for(int c:q.cells) if(POS(s,c,ax,sg)>=max(a,q.u)) G.push_back(c);} 
        if(!starter) continue; bool whole=(kinds&2)==0; if(!whole&&!ext) continue;
        for(int f=2;f<=MD;f++) emit(G,ax,sg,f); } } } }

static void show(const St&s,int bx,int by){ int mnx=99,mny=99,mxx=-99,mxy=-99; for(int i=0;i<s.n;i++){mnx=min(mnx,s.x[i]);mny=min(mny,s.y[i]);mxx=max(mxx,s.x[i]);mxy=max(mxy,s.y[i]);}
  for(int y=mxy;y>=mny;y--){ for(int x=mnx;x<=mxx;x++){ bool on=false; for(int i=0;i<s.n;i++) if(s.x[i]==x&&s.y[i]==y) on=true; putchar(on?'#':'.'); } putchar('\n'); } }
int main(int c,char**v){ X=atoi(v[1]);Y=atoi(v[2]);Z=1; int D=atoi(v[3]); MD=max(X,Y); STRICT=1; string pat=v[4]; // rows top to bottom joined by '/'
  // target mask
  vector<string> rows; { string r; for(char ch:pat){ if(ch=='/'){rows.push_back(r); r.clear();} else r+=ch; } rows.push_back(r); }
  int H=rows.size(), W=rows[0].size(); u64 target=0; for(int y=0;y<H;y++) for(int x=0;x<W;x++) if(rows[H-1-y][x]=='#') target|=1ULL<<(x+X*y);
  // 1) successor sets of old and fast mode 2 must be equal on every state up to depth D-1
  { unordered_set<Key,KH> seen; St s0; s0.n=1; s0.x[0]=s0.y[0]=s0.z[0]=0; s0.ng=0; Key k0; finish(s0,k0); seen.insert(k0); vector<St> fr={s0}; long diff=0, st=0;
    for(int d=1;d<D;d++){ vector<St> nf; for(auto&s:fr){ st++; set<pair<u64,u64>> A,B;
        oldMode2(s,[&](const vector<int>&G,int ax,int sg,int f){ St o; if(!stretch(s,G,ax,sg,f,o)) return; Key k; if(!finish(o,k)) return; A.insert({k.a,k.b^k.c^k.d}); if(seen.insert(k).second) nf.push_back(o); });
        steps(s,2,[&](const vector<int>&G,int ax,int sg,int f){ St o; if(!stretch(s,G,ax,sg,f,o)) return; Key k; if(!finish(o,k)) return; B.insert({k.a,k.b^k.c^k.d}); });
        if(A!=B) diff++; } fr.swap(nf); }
    printf("old and fast shift-rule enumerations: %ld states compared up to depth %d, differing %ld\n",st,D-1,diff); }
  // 2) a shortest general chain to the target, with its steps
  struct Nd{ St s; int par; string how; }; vector<Nd> all; unordered_map<Key,int,KH> idx; St s0; s0.n=1; s0.x[0]=s0.y[0]=s0.z[0]=0; s0.ng=0; Key k0; finish(s0,k0); all.push_back({s0,-1,""}); idx[k0]=0;
  vector<int> fr={0}; int found=-1;
  for(int d=1;d<=D&&found<0;d++){ vector<int> nf; for(int id:fr){ St s=all[id].s;
      steps(s,3,[&](const vector<int>&G,int ax,int sg,int f){ if(found>=0) return; St o; if(!stretch(s,G,ax,sg,f,o)) return; Key k; if(!finish(o,k)) return; if(idx.count(k)) return; char buf[200]; snprintf(buf,200,"axis %s, direction %+d, factor %d, %zu cells in the group",ax==0?"x":"y",sg,f,G.size()); all.push_back({o,id,buf}); idx[k]=all.size()-1; nf.push_back(all.size()-1); if(k.a==target) found=all.size()-1; }); }
    fr.swap(nf); }
  if(found<0){ printf("target not reached\n"); return 0; }
  vector<int> path; for(int x=found;x>=0;x=all[x].par) path.push_back(x); reverse(path.begin(),path.end());
  for(size_t k=0;k<path.size();k++){ if(k) printf("step %zu: %s\n",k,all[path[k]].how.c_str()); show(all[path[k]].s,X,Y); printf("\n"); }
}
