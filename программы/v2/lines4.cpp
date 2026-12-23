// Try to beat doubling: maximise the number of distinct vertical line lengths c after k stretches, any shapes.
#include "core.h"
#include <random>
int cl(const S&s){set<int>v;for(int x=0;x<N;x++){int t=0;for(int y=0;y<N;y++)t+=s.c[x][y];if(t)v.insert(t);}return v.size();}
int main(int c,char**v){W=atoi(v[1]);H=atoi(v[2]);int K=atoi(v[3]);size_t cap=atol(v[4]);mt19937 r(5);S s;memset(&s,0,sizeof s);s.c[0][0]=true;set<S>L{s};
 for(int k=1;k<=K;k++){set<S>n;int mx=0;long cnt=0;vector<vector<S>>b(20);vector<long>seen(20,0);
  for(auto&x:L)all(x,[&](const S&o){int q=cl(o);mx=max(mx,q);cnt++;if(k<K){ auto&z=b[q];seen[q]++;if(z.size()<cap)z.push_back(o);else{size_t i=r()%seen[q];if(i<cap)z[i]=o;}}});
  for(auto&z:b)for(auto&o:z)n.insert(o);
  printf("box %dx%d step %d: results %ld, max distinct lengths %d, limit %d\n",W,H,k,cnt,mx,1<<(k-1));fflush(stdout);L=n;}}
