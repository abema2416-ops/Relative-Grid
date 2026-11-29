// Fast exact BFS in a W x H box: l_alpha (all admissible stretches, enumerated via the tail lemma)
// and l_seg (segment steps: multiply / extend, segments = maximal runs of cells). Compares them.
#include <bits/stdc++.h>
using namespace std;
int W,H,D;
typedef vector<pair<int,int>> Cells;
typedef set<pair<pair<int,int>,pair<int,int>>> Gl;
struct St{Cells c; Gl g;};
bool adj(pair<int,int>a,pair<int,int>b){return abs(a.first-b.first)+abs(a.second-b.second)==1;}
string key(const Cells&c0,const Gl&g0,bool &ok,Cells&cn,Gl&gn){
  int mx=INT_MAX,my=INT_MAX,Mx=INT_MIN,My=INT_MIN;
  for(auto&p:c0){mx=min(mx,p.first);my=min(my,p.second);Mx=max(Mx,p.first);My=max(My,p.second);}
  ok=(Mx-mx<W&&My-my<H); cn.clear(); gn.clear(); if(!ok) return "";
  for(auto p:c0) cn.push_back({p.first-mx,p.second-my}); sort(cn.begin(),cn.end());
  for(auto e:g0){auto a=e.first,b=e.second;a.first-=mx;a.second-=my;b.first-=mx;b.second-=my;if(b<a)swap(a,b);gn.insert({a,b});}
  string k; for(auto&p:cn){k+=char('A'+p.first);k+=char('A'+p.second);} k+='|';
  for(auto&e:gn){k+=char('A'+e.first.first);k+=char('A'+e.first.second);k+=char('A'+e.second.first);k+=char('A'+e.second.second);}
  return k;
}
string ckey(const Cells&c){string k; for(auto&p:c){k+=char('A'+p.first);k+=char('A'+p.second);} return k;}
// apply stretch; returns false if inadmissible
bool doStretch(const St&s,const set<pair<int,int>>&G,int ax,int sg,int f,St&out){
  int a=INT_MAX; for(auto&p:G){int v=sg*(ax?p.second:p.first); a=min(a,v);}
  set<pair<int,int>> R; for(auto&p:s.c) if(!G.count(p)) R.insert(p);
  map<pair<int,int>,vector<pair<int,int>>> img; Cells nc(R.begin(),R.end()); Gl ng;
  for(auto&p:G){int t=sg*(ax?p.second:p.first)-a; vector<pair<int,int>> L;
    for(int j=0;j<f;j++){int q=sg*(a+f*t+j); pair<int,int> P= ax? make_pair(p.first,q):make_pair(q,p.second);
      if(R.count(P)) return false; L.push_back(P);}
    for(int j=0;j+1<f;j++) ng.insert({min(L[j],L[j+1]),max(L[j],L[j+1])});
    for(auto&P:L) nc.push_back(P); img[p]=L;}
  for(auto&e:s.g){ vector<pair<int,int>> P= img.count(e.first)?img[e.first]:vector<pair<int,int>>{e.first};
    vector<pair<int,int>> Q= img.count(e.second)?img[e.second]:vector<pair<int,int>>{e.second}; bool any=false;
    for(auto&x:P)for(auto&y:Q) if(adj(x,y)){ng.insert({min(x,y),max(x,y)});any=true;}
    if(!any) return false;}
  out.c=nc; out.g=ng; return true;
}
// pieces along axis: maximal runs of cells (glued=false) or glued runs (glued=true); in s-coordinates
struct Piece{int line; vector<pair<int,int>> cells; int u,v;}; // u..v in s-coords
vector<Piece> pieces(const St&s,int ax,int sg,bool glued){
  map<int,vector<int>> lines; for(auto&p:s.c){ int ln= ax? p.first:p.second; int pos= ax? p.second:p.first; lines[ln].push_back(pos);}
  vector<Piece> out;
  for(auto&kv:lines){ auto v=kv.second; sort(v.begin(),v.end());
    auto cell=[&](int pos){return ax? make_pair(kv.first,pos):make_pair(pos,kv.first);};
    vector<int> cur={v[0]};
    auto flush=[&](){ Piece P; P.line=kv.first; for(int q:cur) P.cells.push_back(cell(q));
      int a1=sg*cur.front(), a2=sg*cur.back(); P.u=min(a1,a2); P.v=max(a1,a2); out.push_back(P);};
    for(size_t i=1;i<v.size();i++){ bool link= v[i]==cur.back()+1;
      if(link&&glued){auto A=cell(cur.back()),B=cell(v[i]); link= s.g.count({min(A,B),max(A,B)})>0;}
      if(link) cur.push_back(v[i]); else {flush(); cur={v[i]};} }
    flush(); }
  return out;
}
int main(int argc,char**argv){
  W=atoi(argv[1]);H=atoi(argv[2]);D=atoi(argv[3]); int maxf=max(W,H);
  // ---- alpha BFS with tail-lemma enumeration ----
  unordered_map<string,int> la; // cells key -> min depth
  unordered_map<string,pair<string,string>> par; unordered_map<string,string> firstState;
  for(int mode=0;mode<2;mode++){
    unordered_set<string> seen; vector<St> fr; bool ok; Cells cn; Gl gn;
    St st; st.c={{0,0}}; string k=key(st.c,st.g,ok,cn,gn); seen.insert(k); fr.push_back(st);
    unordered_map<string,int> best; best[ckey(st.c)]=0;
    for(int d=1;d<=D;d++){
      vector<St> nf;
      for(auto&s:fr){
        for(int ax=0;ax<2;ax++) for(int sg=-1;sg<=1;sg+=2){
          vector<Piece> P= pieces(s,ax,sg,true); // glued pieces (tail lemma)
          vector<vector<set<pair<int,int>>>> opts; // per anchor
          set<int> anchors; for(auto&p:P) for(int q=p.u;q<=p.v;q++) anchors.insert(q);
          for(int a:anchors){
            if(mode==0){
              // all admissible: per piece options: none / tail from a (if u<=a<=v) / whole (if u>a)
              vector<vector<set<pair<int,int>>>> choice;
              vector<int> idx; vector<set<pair<int,int>>> opt;
              vector<vector<set<pair<int,int>>>> perPiece;
              for(auto&p:P){ vector<set<pair<int,int>>> o;
                if(p.u<=a&&a<=p.v){ set<pair<int,int>> T; for(auto&c:p.cells){int sc=sg*(ax?c.second:c.first); if(sc>=a) T.insert(c);} o.push_back(T);}
                else if(p.u>a){ set<pair<int,int>> T(p.cells.begin(),p.cells.end()); o.push_back(T);}
                if(!o.empty()) perPiece.push_back(o);}
              int m=perPiece.size(); if(m>20) {fprintf(stderr,"too many pieces\n"); continue;}
              for(unsigned msk=1;msk<(1u<<m);msk++){
                set<pair<int,int>> G; bool hasA=false;
                for(int b=0;b<m;b++) if(msk>>b&1){ for(auto&c:perPiece[b][0]) G.insert(c);}
                for(auto&c:G) if(sg*(ax?c.second:c.first)==a) hasA=true;
                if(!hasA) continue;
                for(int f=2;f<=maxf;f++){ St o; if(!doStretch(s,G,ax,sg,f,o)) continue;
                  string kk=key(o.c,o.g,ok,cn,gn); if(!ok) continue;
                  if(seen.insert(kk).second){ St oo; oo.c=cn; oo.g=gn; nf.push_back(oo); string ck=ckey(cn);
                    bool okk; Cells c2; Gl g2; string pk=key(s.c,s.g,okk,c2,g2);
                    string desc="ax="+to_string(ax)+" s="+to_string(sg)+" f="+to_string(f)+" G="; for(auto&c:G){desc+="("+to_string(c.first)+","+to_string(c.second)+")";}
                    desc+=" from "+ckey(s.c);
                    par[kk]={pk,desc};
                    if(!best.count(ck)){ best[ck]=d; firstState[ck]=kk;} } }
              }
            }
          }
          if(mode==1){
            // segment steps on maximal runs of cells: multiply (common start) / extend (common end)
            vector<Piece> S= pieces(s,ax,sg,false);
            for(int kind=0;kind<2;kind++){
              map<int,vector<int>> groups; for(int i=0;i<(int)S.size();i++){ int k2= kind==0? S[i].u : S[i].v; groups[k2].push_back(i);}
              for(auto&gv:groups){ int m=gv.second.size(); if(m>16) continue;
                for(unsigned msk=1;msk<(1u<<m);msk++){ set<pair<int,int>> G;
                  for(int b=0;b<m;b++) if(msk>>b&1){ auto&p=S[gv.second[b]];
                    if(kind==0) G.insert(p.cells.begin(),p.cells.end());
                    else for(auto&c:p.cells) if(sg*(ax?c.second:c.first)==p.v) G.insert(c);}
                  for(int f=2;f<=maxf;f++){ St o; if(!doStretch(s,G,ax,sg,f,o)) continue;
                    string kk=key(o.c,o.g,ok,cn,gn); if(!ok) continue;
                    if(seen.insert(kk).second){ St oo; oo.c=cn; oo.g=gn; nf.push_back(oo); string ck=ckey(cn); if(!best.count(ck)) best[ck]=d; } } } } }
          }
        }
      }
      fr=nf; fprintf(stderr,"mode %d depth %d: %zu states, %zu shapes\n",mode,d,nf.size(),best.size());
    }
    if(mode==0) la=best;
    else {
      long eq=0,diff=0; for(auto&kv:la){ auto it=best.find(kv.first); if(it!=best.end()&&it->second==kv.second) eq++; else { diff++; if(diff<=5){ fprintf(stderr,"DIFF %s alpha=%d seg=%d\n",kv.first.c_str(),kv.second, it==best.end()?-1:it->second);
            string k3=firstState[kv.first]; while(par.count(k3)){ fprintf(stderr,"   step: %s\n",par[k3].second.c_str()); k3=par[k3].first; }} } }
      printf("box %dx%d depth<=%d: shapes %zu, equal %ld, different %ld\n",W,H,D,la.size(),eq,diff);
      map<int,int> hist; for(auto&kv:la) hist[kv.second]++; for(auto&h:hist) printf("  l=%d: %d shapes\n",h.first,h.second);
    }
  }
}
