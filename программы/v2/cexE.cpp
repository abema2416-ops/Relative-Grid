// All sets reachable by 3 steps of measure E (relaxation as in emeasure.py); list 4-sets in [1..M] not covered.
#include <bits/stdc++.h>
using namespace std; int M; typedef pair<vector<int>,bool> S;
void nxt(const S&s,function<void(const S&)>cb){ auto&v=s.first; int mx=v.back();
  auto put=[&](vector<int> w,bool b){sort(w.begin(),w.end());w.erase(unique(w.begin(),w.end()),w.end());cb({w,b});};
  for(int a=0;a<mx;a++)for(int f=2;f<=M+1;f++){auto w=v;bool b=s.second,any=false;for(int h:v)if(h>a){int x=a+f*(h-a);if(x<=M){w.push_back(x);any=true;}else b=true;}put(w,b);if(!any)break;}
  for(int m=1;m<=mx;m++)for(int f=2;f<=M+1;f++){auto w=v;bool b=s.second,any=false;for(int h:v){int x=f*min(h,m)+max(h-m,0);if(x<=M){w.push_back(x);any=true;}else b=true;}put(w,b);if(!any)break;}
  int top=s.second?M:mx; for(int k=2;k<=top;k++){auto w=v;w.push_back(k);put(w,s.second);} }
int main(int c,char**a){M=atoi(a[1]); set<S> L{{{1},false}}; for(int d=0;d<2;d++){set<S>n;for(auto&s:L)nxt(s,[&](const S&t){n.insert(t);});L=n;}
  int B=M+1; vector<bool> ok((size_t)B*B*B*B); auto id=[&](int p,int q,int r,int t){return (((size_t)p*B+q)*B+r)*B+t;};
  for(auto&s:L)nxt(s,[&](const S&t){auto&v=t.first;int n=v.size();for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++)for(int l=k+1;l<n;l++)ok[id(v[i],v[j],v[k],v[l])]=true;});
  long bad=0,tot=0;for(int p=1;p<B;p++)for(int q=p+1;q<B;q++)for(int r=q+1;r<B;r++)for(int t=r+1;t<B;t++){tot++;if(!ok[id(p,q,r,t)]&&bad++<3)printf("  E>3: %d,%d,%d,%d\n",p,q,r,t);}
  printf("M=%d: level-2 states %zu; four-sets %ld; with E>3: %ld\n",M,L.size(),tot,bad);}
