// C version of the bodies search. Field W x H, up to 4 separate solid bodies, rule P3.
// A move stretches ONE body: axis, direction, floor a, factor f in {2,3}; cells beyond the floor move outward.
// Search: random tasks (target = start after a few random moves). "k-body dead end": a first move after which
// all bodies together cannot reach the target within D moves, but every subset with one body removed still can.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 14
#define H 1
#define NC (W*H)
#ifndef BAR
#define BAR 1
#endif
typedef unsigned __int128 K;
typedef struct{unsigned char c[NC];} S;   // 0 empty, b+1 body b
static int nb;
static K key(const S*s){K k=0; for(int i=0;i<NC;i++)k=k*8+s->c[i]; return k;}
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

// Hand-made wire: n one-cell bodies at x = 0,2,4,.. (one empty cell between neighbours), free space to the right.
// Target: built by moving the LAST body first (jump right, factor 2), then the one before it, and so on.
// Check: (1) shortest build = n; (2) which first moves keep the target reachable? Expect: only the far end.
int main(){ for(nb=2;nb<=6;nb++){ S s; memset(&s,0,sizeof s); for(int b=0;b<nb;b++) s.c[2*b]=b+1;
  S T=s; for(int b=nb-1;b>=0;b--){ int x=-1; for(int i=0;i<W;i++) if(T.c[i]==b+1){x=i;break;}
    S o; if(!apply(&T,b,0,1,x-1,2,&o)){printf("build failed\n");return 1;} T=o; }
  int full=(1<<nb)-1, L=reach(&s,&T,full,nb+1);
  int good[8]={0},bad[8]={0}, blocked[8]={0};
  for(int b=0;b<nb;b++){ int any=0; for(int ax=0;ax<2;ax++)for(int dd=-1;dd<=1;dd+=2)for(int a=-1;a<=(ax?H:W);a++)for(int f=2;f<=3;f++){
      S X; if(!apply(&s,b,ax,dd,a,f,&X))continue; any=1; int r=reach(&X,&T,full,nb+1); if(r>=0)good[b]++; else bad[b]++; }
    if(!any) blocked[b]=1; }
  printf("bodies %d: shortest build = %d.  first moves keeping the target reachable, per body (left to right):",nb,L);
  for(int b=0;b<nb;b++) printf(" %c:%d", 'A'+b, good[b]); printf("   (moves that lead to a dead end:"); for(int b=0;b<nb;b++) printf(" %d",bad[b]); printf(")\n");
  printf("  start:  "); show(&s); printf("  target: "); show(&T); }
}
