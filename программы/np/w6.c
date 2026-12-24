// C version of the bodies search. Field W x H, up to 4 separate solid bodies, rule P3.
// A move stretches ONE body: axis, direction, floor a, factor f in {2,3}; cells beyond the floor move outward.
// Search: random tasks (target = start after a few random moves). "k-body dead end": a first move after which
// all bodies together cannot reach the target within D moves, but every subset with one body removed still can.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 6
#define H 3
#define NC (W*H)
typedef unsigned __int128 K;
typedef struct{unsigned char c[NC];} S;   // 0 empty, b+1 body b
static int nb;
static K key(const S*s){K k=0; for(int i=0;i<NC;i++)k=k*5+s->c[i]; return k;}
// hash set
static K*tab; static unsigned char*used; static size_t cap;
static void hclear(size_t n){ if(cap<n){free(tab);free(used);cap=n;tab=malloc(cap*sizeof(K));used=malloc(cap);} memset(used,0,cap);}
static int hins(K k){ unsigned long long h=(unsigned long long)k*0x9E3779B97F4A7C15ULL^(unsigned long long)(k>>64)*0xC2B2AE3D27D4EB4FULL; size_t i=h%cap;
 while(used[i]){ if(tab[i]==k)return 0; i=(i+1)%cap;} used[i]=1; tab[i]=k; return 1;}
static int apply(const S*s,int b,int ax,int d,int a,int f,S*o){ *o=*s; int moved=0;
 for(int i=0;i<NC;i++) if(s->c[i]==b+1){ int x=i%W,y=i/W,p=ax?y:x; int by= d>0? p>=a : p<=a; if(by){o->c[i]=0;moved=1;} }
 if(!moved)return 0;
 for(int i=0;i<NC;i++) if(s->c[i]==b+1){ int x=i%W,y=i/W,p=ax?y:x; int by= d>0? p>=a : p<=a; if(!by)continue;
  for(int j=0;j<f;j++){ int q= d>0? a+f*(p-a)+j : a-(f*(a-p)+j); int nx=ax?x:q, ny=ax?q:y; if(nx<0||nx>=W||ny<0||ny>=H)return 0;
   int k=ny*W+nx; if(o->c[k]&&o->c[k]!=b+1)return 0; o->c[k]=b+1; } }
 return memcmp(o,s,sizeof *s)!=0; }
// project: keep only bodies in mask
static S proj(const S*s,int mask){S o=*s; for(int i=0;i<NC;i++) if(o.c[i]&&!(mask>>(o.c[i]-1)&1)) o.c[i]=0; return o;}
#define MAXF 400000
static S fr[2][MAXF];
// shortest moves from s to t within D, only bodies in mask move; -1 if not
static int reach(const S*s0,const S*t0,int mask,int D){ S s=proj(s0,mask),t=proj(t0,mask); K kt=key(&t);
 hclear(1<<22); int n=1,cur=0; fr[0][0]=s; hins(key(&s));
 for(int d=0;d<=D;d++){ for(int i=0;i<n;i++) if(key(&fr[cur][i])==kt) return d; if(d==D)break; int m=0;
  for(int i=0;i<n;i++) for(int b=0;b<nb;b++){ if(!(mask>>b&1))continue; for(int ax=0;ax<2;ax++)for(int dd=-1;dd<=1;dd+=2)for(int a=-1;a<=(ax?H:W);a++)for(int f=2;f<=3;f++){
     S o; if(!apply(&fr[cur][i],b,ax,dd,a,f,&o))continue; if(hins(key(&o))){ if(m>=MAXF)return -2; fr[cur^1][m++]=o; } } }
  cur^=1; n=m; if(!n)break; }
 return -1; }
static void show(const S*s){ for(int y=H-1;y>=0;y--){ for(int x=0;x<W;x++){int v=s->c[y*W+x]; putchar(v?'A'+v-1:'.');} putchar('\n'); } }
int main(){ nb=3; S s; memset(&s,0,sizeof s); s.c[0*W+2]=1; s.c[0*W+3]=2; s.c[2*W+2]=3;
 S T; memset(&T,0,sizeof T); for(int x=3;x<=5;x++){T.c[1*W+x]=1;T.c[2*W+x]=1;T.c[0*W+x]=2;} T.c[2*W+2]=3;
 S X; memset(&X,0,sizeof X); X.c[0*W+2]=1; X.c[0*W+4]=2; X.c[0*W+5]=2; X.c[2*W+2]=3;
 printf("l(start)=%d  l(after bad)=%d  pairs: %d %d %d\n",reach(&s,&T,7,5),reach(&X,&T,7,5),reach(&X,&T,3,5),reach(&X,&T,5,5),reach(&X,&T,6,5)); }
