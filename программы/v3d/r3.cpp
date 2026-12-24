// Faithful 3D grid model in C++ (same rules as g3.py): tail rule, P3 no overlap, P5 every glue kept.
// BFS over relief paths in box X*Y*Z. Per state: for each (axis, dir, anchor, f), number of distinct result RELIEF SHAPES.
// Reports max log2(distinct shapes)/M (M = columns of the result) and statistics of cracks.
#include <bits/stdc++.h>
using namespace std;
int X,Y,Z; const int MX=128;
typedef bitset<MX> B; typedef bitset<3*MX> GL;
inline int id(int x,int y,int z){return (x*Y+y)*Z+z;}
struct St{B c; GL g; bool operator==(const St&o)const{return c==o.c&&g==o.g;}};
struct H{size_t operator()(const St&s)const{return hash<B>()(s.c)*1315423911u^hash<GL>()(s.g);}};
inline int gi(int p,int ax){return p*3+ax;} // glue between p and p+e_ax
int cx[MX],cy[MX],cz[MX];
bool in(int x,int y,int z){return x>=0&&y>=0&&z>=0&&x<X&&y<Y&&z<Z;}
// normalize: shift min to 0 (relief always has min 0 on all axes when valid; we just check)
bool relief(const B&c,vector<int>*hs=nullptr){ int mx=-1,my=-1; for(int p=0;p<X*Y*Z;p++)if(c[p]){mx=max(mx,cx[p]);my=max(my,cy[p]);}
 if(mx<0)return false; for(int x=0;x<=mx;x++)for(int y=0;y<=my;y++){ int h=0; while(h<Z&&c[id(x,y,h)])h++; if(!h)return false; for(int z=h;z<Z;z++)if(c[id(x,y,z)])return false; if(hs)hs->push_back(h);} 
 for(int p=0;p<X*Y*Z;p++)if(c[p]&&(cx[p]>mx||cy[p]>my))return false; return true;}
// stretch: group G, axis ax, sign sg (+1 only; -1 handled by mirror via coordinate transform), anchor a, factor f
bool stretch(const St&s,const B&G,int ax,int sg,int a,int f,St&o){
 o.c.reset(); o.g.reset(); B R=s.c&~G; o.c=R; static int img0[MX];
 for(int p=0;p<X*Y*Z;p++)if(G[p]){ int c3[3]={cx[p],cy[p],cz[p]}; int t=sg*c3[ax]-a; int lim=(ax==0?X:ax==1?Y:Z);
   for(int j=0;j<f;j++){ int q=sg*(a+f*t+j); if(q<0||q>=lim)return false; int d[3]={c3[0],c3[1],c3[2]}; d[ax]=q; int P=id(d[0],d[1],d[2]); if(R[P]||o.c[P]&&!R[P]&&false)return false; if(o.c[P])return false; o.c[P]=1;
     if(j){ int Q=P; int d2[3]={d[0],d[1],d[2]}; d2[ax]-=sg; int Pp=id(d2[0],d2[1],d2[2]); int lo=min(P,Pp); o.g[gi(lo,ax)]=1; (void)Q;} }
   img0[p]=sg*(a+f*t); }
 // P5
 for(int p=0;p<X*Y*Z;p++)if(s.c[p])for(int ax2=0;ax2<3;ax2++)if(s.g[gi(p,ax2)]){
   int c1[3]={cx[p],cy[p],cz[p]}; int c2[3]={c1[0],c1[1],c1[2]}; c2[ax2]++; int q=id(c2[0],c2[1],c2[2]);
   // image ranges along ax
   auto rng=[&](int r,int*cc,int&lo,int&hi){ if(G[r]){int b=img0[r]; lo=min(b,b+sg*(f-1)); hi=max(b,b+sg*(f-1));} else {lo=hi=cc[ax];} };
   int l1,h1,l2,h2; rng(p,c1,l1,h1); rng(q,c2,l2,h2); bool ok=false;
   if(ax2==ax){ // along stretch axis: images adjacent?
     for(int u=l1;u<=h1&&!ok;u++)for(int v=l2;v<=h2&&!ok;v++)if(abs(u-v)==1){ok=true; int d[3]={c1[0],c1[1],c1[2]}; d[ax]=min(u,v); o.g[gi(id(d[0],d[1],d[2]),ax)]=1;} }
   else { int lo=max(l1,l2),hi=min(h1,h2); if(lo<=hi){ok=true; for(int u=lo;u<=hi;u++){int d[3]={c1[0],c1[1],c1[2]}; d[ax]=u; o.g[gi(id(d[0],d[1],d[2]),ax2)]=1;}} }
   if(!ok)return false; }
 return true;}
St mirror(const St&s,int ax){ int ext=0; for(int p=0;p<X*Y*Z;p++)if(s.c[p]){int c3[3]={cx[p],cy[p],cz[p]}; ext=max(ext,c3[ax]);}
 St t; t.c.reset(); t.g.reset();
 for(int p=0;p<X*Y*Z;p++){ int c3[3]={cx[p],cy[p],cz[p]}; if(s.c[p]){int d[3]={c3[0],c3[1],c3[2]}; d[ax]=ext-c3[ax]; t.c[id(d[0],d[1],d[2])]=1;}
  for(int k=0;k<3;k++)if(s.g[gi(p,k)]){ int d[3]={c3[0],c3[1],c3[2]}; if(k==ax)d[ax]=ext-c3[ax]-1; else d[ax]=ext-c3[ax]; t.g[gi(id(d[0],d[1],d[2]),k)]=1; } }
 return t; }
int main(int argc,char**argv){X=atoi(argv[1]);Y=atoi(argv[2]);Z=atoi(argv[3]);int D=atoi(argv[4]);int CAP=argc>5?atoi(argv[5]):22;
 for(int x=0;x<X;x++)for(int y=0;y<Y;y++)for(int z=0;z<Z;z++){int p=id(x,y,z);cx[p]=x;cy[p]=y;cz[p]=z;}
 St s0; s0.c.reset(); s0.g.reset(); s0.c[id(0,0,0)]=1;
 unordered_set<St,H> seen{s0}; vector<St> L{s0}; map<int,double> worst; map<int,string> ex; long skipped=0; map<int,long> crackHist;
 for(int d=1;d<=D;d++){ vector<St> nx; long tested=0;
  for(auto&s:L){ int M0=0;
   for(int ax=0;ax<3;ax++)for(int mir=0;mir<2;mir++){ const int sg=1; St S=mir?mirror(s,ax):s; int lim=(ax==0?X:ax==1?Y:Z);
    set<int> anchors; for(int p=0;p<X*Y*Z;p++)if(S.c[p]){int c3[3]={cx[p],cy[p],cz[p]}; anchors.insert(sg*c3[ax]);}
    for(int a:anchors){ // pieces along ax
      vector<B> anch,rest; vector<char> used(X*Y*Z,0);
      for(int p=0;p<X*Y*Z;p++)if(S.c[p]&&!used[p]){ int c3[3]={cx[p],cy[p],cz[p]};
        // walk back to piece start
        int d0[3]={c3[0],c3[1],c3[2]}; while(true){int e[3]={d0[0],d0[1],d0[2]}; e[ax]--; if(e[ax]<0)break; int q=id(e[0],e[1],e[2]); if(!S.c[q]||!S.g[gi(q,ax)])break; d0[ax]--;}
        vector<int> cells; int e[3]={d0[0],d0[1],d0[2]}; while(true){int q=id(e[0],e[1],e[2]); cells.push_back(q); used[q]=1; if(!S.g[gi(q,ax)])break; e[ax]++; if(e[ax]>=lim||!S.c[id(e[0],e[1],e[2])])break;}
        int u=INT_MAX,v=INT_MIN; for(int q:cells){int cc[3]={cx[q],cy[q],cz[q]}; u=min(u,sg*cc[ax]); v=max(v,sg*cc[ax]);}
        B b; if(u<=a&&a<=v){for(int q:cells){int cc[3]={cx[q],cy[q],cz[q]}; if(sg*cc[ax]>=a)b[q]=1;} anch.push_back(b);} else if(u>a){for(int q:cells)b[q]=1; rest.push_back(b);} }
      if(anch.empty())continue; if((int)(anch.size()+rest.size())>CAP){skipped++;continue;}
      for(int f=2;f<=lim;f++){ unordered_set<string> shapes; int Mres=0;
        for(long ma=1;ma<(1L<<anch.size());ma++){ B A; for(size_t i=0;i<anch.size();i++)if(ma>>i&1)A|=anch[i];
          for(long mr=0;mr<(1L<<rest.size());mr++){ B G=A; for(size_t i=0;i<rest.size();i++)if(mr>>i&1)G|=rest[i];
            St o; if(!stretch(S,G,ax,sg,a,f,o))continue;
            // normalize for sg=-1: shift so min is 0
            int mn[3]={INT_MAX,INT_MAX,INT_MAX}; for(int p=0;p<X*Y*Z;p++)if(o.c[p]){mn[0]=min(mn[0],cx[p]);mn[1]=min(mn[1],cy[p]);mn[2]=min(mn[2],cz[p]);}
            if(mn[0]||mn[1]||mn[2]){ St t; t.c.reset(); t.g.reset(); for(int p=0;p<X*Y*Z;p++){ if(o.c[p])t.c[id(cx[p]-mn[0],cy[p]-mn[1],cz[p]-mn[2])]=1; for(int k=0;k<3;k++)if(o.g[gi(p,k)])t.g[gi(id(cx[p]-mn[0],cy[p]-mn[1],cz[p]-mn[2]),k)]=1;} o=t; }
            if(mir)o=mirror(o,ax); vector<int> hs; if(!relief(o.c,&hs))continue;
            string key(hs.begin(),hs.end()); int mxx=0; for(int p=0;p<X*Y*Z;p++)if(o.c[p])mxx=max(mxx,cx[p]); key.push_back((char)mxx); shapes.insert(key); Mres=max(Mres,(int)hs.size());
            if(!seen.count(o)){seen.insert(o); nx.push_back(o);} }}
        if(shapes.size()>1&&ax<2){ double b=log2((double)shapes.size())/Mres; if(b>worst[Mres]){worst[Mres]=b; vector<int> hs; relief(S.c,&hs); string e2; for(int h:hs)e2+=to_string(h); ex[Mres]="from "+e2+" ax"+to_string(ax)+" a"+to_string(a)+" f"+to_string(f)+" n"+to_string(shapes.size());}}
      } } }
  }
  for(auto&o:nx){ int mxc=0; for(int x=0;x<X;x++)for(int y=0;y<Y;y++){int k=0; for(int z=0;z+1<Z;z++)if(o.c[id(x,y,z)]&&o.c[id(x,y,z+1)]&&!o.g[gi(id(x,y,z),2)])k++; mxc=max(mxc,k);} crackHist[mxc]++; }
  L.swap(nx); fprintf(stderr,"depth %d: new states %zu, skipped %ld\n",d,L.size(),skipped); }
 printf("most crack levels in one column (all states): "); for(auto&kv:crackHist)printf("%d:%ld ",kv.first,kv.second); printf("\n");
 printf("sideways, fixed (axis,dir,anchor,f): max log2(distinct result shapes)/M\n"); for(auto&kv:worst)printf("  M=%d  %.3f  %s\n",kv.first,kv.second,ex[kv.first].c_str());
}
