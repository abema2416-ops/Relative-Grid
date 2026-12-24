// Box 10x10x10. Figures grown from one cell by random stretches. A stretch: axis, anchor a, factor f,
// group = figure cells with coord>=a whose cross-section lies in a rectangle R. Each group cell x -> a+f(x-a)..+f-1.
// Valid: inside box, image does not hit cells left in place (rule P3). Glues are NOT modelled (simplification).
// Test: two stretches X, Y both valid on S. Do XY and YX both work? Same result?
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define B 10
typedef struct{unsigned char c[B][B][B];} F;
typedef struct{int ax,a,f,u0,u1,v0,v1; unsigned char t[B][B],e[B][B];} M;
static int get(const F*s,int ax,int x,int u,int v){ if(ax==0)return s->c[x][u][v]; if(ax==1)return s->c[u][x][v]; return s->c[u][v][x]; }
static void put(F*s,int ax,int x,int u,int v){ if(ax==0)s->c[x][u][v]=1; else if(ax==1)s->c[u][x][v]=1; else s->c[u][v][x]=1; }
static int apply(const F*s,M m,F*o){ memset(o,0,sizeof *o); int moved=0;
 for(int x=0;x<B;x++)for(int u=0;u<B;u++)for(int v=0;v<B;v++){ if(!get(s,m.ax,x,u,v))continue;
  int g= x>=m.t[u][v] && x<=m.e[u][v] && u>=m.u0&&u<=m.u1&&v>=m.v0&&v<=m.v1; if(!g)put(o,m.ax,x,u,v); else moved=1; }
 if(!moved)return 3;
 for(int x=0;x<B;x++)for(int u=0;u<B;u++)for(int v=0;v<B;v++){ if(!get(s,m.ax,x,u,v))continue;
  int g= x>=m.t[u][v] && x<=m.e[u][v] && u>=m.u0&&u<=m.u1&&v>=m.v0&&v<=m.v1; if(!g)continue;
  for(int j=0;j<m.f;j++){int q=m.a+m.f*(x-m.a)+j; if(q>=B)return 2; if(get(o,m.ax,q,u,v))return 0; put(o,m.ax,q,u,v);} }
 return 1; }
static int ok(int x){return x==1;}
static int r(int n){return rand()%n;}
static M rm(){M m; m.ax=r(3); m.a=r(B); m.f=2+r(3); m.u0=r(B); m.u1=m.u0+r(B-m.u0); m.v0=r(B); m.v1=m.v0+r(B-m.v0); for(int u=0;u<B;u++)for(int v=0;v<B;v++) { m.t[u][v]= (r(3)==0)? m.a+r(B-m.a) : m.a; m.e[u][v]= (r(3)==0)? m.t[u][v]+r(B-m.t[u][v]) : B; } return m;}
int main(int argc,char**argv){ srand(argc>1?atoi(argv[1]):1); long tot=0,comm=0,diff=0,blk=0,ex=0;
 for(int t=0;t<20000;t++){ F s; memset(&s,0,sizeof s); s.c[0][0][0]=1; int steps=1+r(6);
  for(int k=0,tries=0;k<steps&&tries<2000;tries++){ F o; if(apply(&s,rm(),&o)==1){s=o;k++;} }
  for(int p=0;p<200;p++){ M X=rm(),Y=rm(); F sx,sy,xy,yx; if(apply(&s,X,&sx)!=1||apply(&s,Y,&sy)!=1)continue;
   int A=apply(&sx,Y,&xy), Bb=apply(&sy,X,&yx); if(A>=2||Bb>=2)continue; int a=A==1,b=Bb==1; tot++;
   int nc=0; for(int i=0;i<B*B*B;i++)nc+=((unsigned char*)s.c)[i];
   if((a^b)&&nc<=8&&ex<2){ex++; printf(a?"XY works, YX blocked":"YX works, XY blocked"); printf(" | ONEWAY: cells %d\n",nc); for(int x=0;x<B;x++)for(int u=0;u<B;u++)for(int v=0;v<B;v++)if(s.c[x][u][v])printf(" (%d,%d,%d)",x,u,v); printf("\n X ax%d a%d f%d u%d-%d v%d-%d | Y ax%d a%d f%d u%d-%d v%d-%d\n",X.ax,X.a,X.f,X.u0,X.u1,X.v0,X.v1,Y.ax,Y.a,Y.f,Y.u0,Y.u1,Y.v0,Y.v1);}
   if(a&&b){ if(!memcmp(&xy,&yx,sizeof xy))comm++; else diff++; } else if(a||b) blk++; } }
 printf("pairs %ld  same result %ld (%.1f%%)  both work, different %ld (%.1f%%)  one order blocked %ld (%.1f%%)  both blocked %ld\n",
  tot,comm,100.0*comm/tot,diff,100.0*diff/tot,blk,100.0*blk/tot,tot-comm-diff-blk); }
