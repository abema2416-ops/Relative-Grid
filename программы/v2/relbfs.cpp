// Exact l_rel (all intermediate figures are reliefs) for every relief in a W x H box, by BFS.
#include "core.h"
int main(int c,char**v){W=atoi(v[1]);H=atoi(v[2]);int D=atoi(v[3]);S s;memset(&s,0,sizeof s);s.c[0][0]=true;
 set<S> seen{s}; vector<S> L{s}; map<vector<int>,int> best; best[{1}]=0;
 for(int d=1;d<=D;d++){vector<S> n; for(auto&x:L) all(x,[&](const S&o){ auto h=hts(o); if(h.empty())return; if(seen.insert(o).second){n.push_back(o); if(!best.count(h))best[h]=d;}});
  L=n; long full=0; for(auto&kv:best) if((int)kv.first.size()==W) full++;
  fprintf(stderr,"depth %d: new states %zu, reliefs found %zu (width %d: %ld)\n",d,n.size(),best.size(),W,full);}
 for(auto&kv:best){ for(int x:kv.first)printf("%d ",x); printf(": %d\n",kv.second);} }
