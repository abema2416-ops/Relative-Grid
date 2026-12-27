
#include <stdio.h>
#include <stdlib.h>
#define S 48
static char v[S][S][S]; static long long c[40]; static int N;
static void go(int x,int y,int z,int d){c[d]++; if(d==N)return;
 static const int D[6][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
 for(int k=0;k<6;k++){int a=x+D[k][0],b=y+D[k][1],e=z+D[k][2]; if(!v[a][b][e]){v[a][b][e]=1;go(a,b,e,d+1);v[a][b][e]=0;}}}
int main(int q,char**w){N=atoi(w[1]);int m=S/2;v[m][m][m]=1;v[m+1][m][m]=1;go(m+1,m,m,1);for(int d=1;d<=N;d++)printf("%lld\n",c[d]*6);}
