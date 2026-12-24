// Box 10x10x10 with several separate objects (random bricks, no glue between objects).
// A stretch acts on ONE object: axis, anchor plane a, factor f; its cells beyond a move outward (x -> a+f(x-a)..+f-1).
// Rule P3: the image may not hit other objects or the box wall (wall cases are skipped).
// Two stretches X (object i), Y (object j): do XY and YX both work?
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define B 10
#define K 6
typedef struct{unsigned char c[B][B][B];} F;   // value = object id+1
typedef struct{int ob,ax,a,f;} M;
static int r(int n){return rand()%n;}
static unsigned char*at(F*s,int ax,int x,int u,int v){ return ax==0?&s->c[x][u][v]:ax==1?&s->c[u][x][v]:&s->c[u][v][x]; }
static int apply(const F*s0,M m,F*o){ F s=*s0; *o=s; int moved=0;
 for(int x=0;x<B;x++)for(int u=0;u<B;u++)for(int v=0;v<B;v++){unsigned char*p=at(o,m.ax,x,u,v); if(*p==m.ob+1&&x>=m.a){*p=0;moved=1;}}
 if(!moved)return 3;
 for(int x=0;x<B;x++)for(int u=0;u<B;u++)for(int v=0;v<B;v++){ if(*at(&s,m.ax,x,u,v)!=m.ob+1||x<m.a)continue;
  for(int j=0;j<m.f;j++){int q=m.a+m.f*(x-m.a)+j; if(q>=B)return 2; unsigned char*p=at(o,m.ax,q,u,v); if(*p&&*p!=m.ob+1)return 0; *p=m.ob+1;}}
 return 1;}
int main(int argc,char**argv){ srand(argc>1?atoi(argv[1]):1); long tot=0,same=0,diff=0,one=0,both=0; int shown=0;
 for(int t=0;t<30000;t++){ F s; memset(&s,0,sizeof s); int n=2+r(K-1);
  for(int k=0;k<n;k++){ int x0=r(B),y0=r(B),z0=r(B),dx=r(3),dy=r(3),dz=r(3),ok=1;
   for(int x=x0;x<=x0+dx&&ok;x++)for(int y=y0;y<=y0+dy&&ok;y++)for(int z=z0;z<=z0+dz&&ok;z++) if(x>=B||y>=B||z>=B||s.c[x][y][z])ok=0;
   if(ok) for(int x=x0;x<=x0+dx;x++)for(int y=y0;y<=y0+dy;y++)for(int z=z0;z<=z0+dz;z++) s.c[x][y][z]=k+1; }
  for(int p=0;p<100;p++){ M X={r(n),r(3),r(B),2+r(2)},Y={r(n),r(3),r(B),2+r(2)}; if(X.ob==Y.ob)continue;
   F a1,b1,ab,ba; if(apply(&s,X,&a1)!=1||apply(&s,Y,&b1)!=1)continue;
   int A=apply(&a1,Y,&ab),Bb=apply(&b1,X,&ba); if(A>=2||Bb>=2)continue; tot++;
   if(A==1&&Bb==1){ if(!memcmp(&ab,&ba,sizeof ab))same++; else diff++; } else if(A==1||Bb==1){ one++;
     if(shown<1){shown++; printf("example: X = object %d axis %d floor %d x%d; Y = object %d axis %d floor %d x%d; %s\n",X.ob,X.ax,X.a,X.f,Y.ob,Y.ax,Y.a,Y.f,A==1?"X then Y works, Y then X blocked":"Y then X works, X then Y blocked");} }
   else both++; } }
 printf("pairs %ld | both orders work, same result %ld (%.1f%%) | different %ld (%.1f%%) | one order blocked %ld (%.1f%%) | either one, not both %ld (%.1f%%)\n",
  tot,same,100.*same/tot,diff,100.*diff/tot,one,100.*one/tot,both,100.*both/tot); }
