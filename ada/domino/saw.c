// Число несамопересекающихся путей длины n на квадратной решётке (ядро L: полный перебор).
#include <stdio.h>
#include <stdlib.h>
#define S 64
static char vis[S][S]; static long long cnt[40]; static int N;
static void go(int x,int y,int d){ cnt[d]++; if(d==N) return;
  static const int dx[4]={1,-1,0,0},dy[4]={0,0,1,-1};
  for(int k=0;k<4;k++){int a=x+dx[k],b=y+dy[k]; if(!vis[a][b]){vis[a][b]=1; go(a,b,d+1); vis[a][b]=0;}}}
int main(int c,char**v){N=atoi(v[1]); vis[S/2][S/2]=1; vis[S/2+1][S/2]=1; go(S/2+1,S/2,1);  // первый шаг вправо, ×4
  for(int d=1;d<=N;d++) printf("%d %lld\n",d,cnt[d]*4); return 0;}
