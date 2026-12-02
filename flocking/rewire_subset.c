// Degree-preserving double-edge swaps restricted to a chosen set of edge slots (subgraph damage).
// Same rules as rewire_swap.c, but both slots of a swap are drawn from the movable list; the duplicate
// check still covers ALL edges. usage: rewire_subset pre.bin post.bin E movable.bin M attempts_per_movable seed out_post.bin
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint64_t u64; typedef uint32_t u32;
static u64 rs[4];
static inline u64 rotl(u64 x,int k){return (x<<k)|(x>>(64-k));}
static inline u64 rnd(void){u64 r=rotl(rs[1]*5,7)*9,t=rs[1]<<17;rs[2]^=rs[0];rs[3]^=rs[1];rs[1]^=rs[2];rs[0]^=rs[3];rs[2]^=t;rs[3]=rotl(rs[3],45);return r;}
static u64 sm(u64 *x){u64 z=(*x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
#define EMPTY (~0ULL)
static u64 *tab; static u64 mask;
static inline u64 hh(u64 k){u64 x=k;return sm(&x);}
static inline int has(u64 k){u64 i=hh(k)&mask;while(tab[i]!=EMPTY){if(tab[i]==k)return 1;i=(i+1)&mask;}return 0;}
static void ins(u64 k){u64 i=hh(k)&mask;while(tab[i]!=EMPTY)i=(i+1)&mask;tab[i]=k;}
static void del(u64 k){u64 i=hh(k)&mask;while(tab[i]!=k)i=(i+1)&mask;
  u64 j=i;for(;;){j=(j+1)&mask;if(tab[j]==EMPTY)break;u64 h=hh(tab[j])&mask;
    int stay=(i<=j)?(i<h&&h<=j):(i<h||h<=j); if(stay)continue; tab[i]=tab[j]; i=j;}
  tab[i]=EMPTY;}
static inline u64 key(u32 a,u32 b){return ((u64)a<<32)|b;}
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage\n");return 1;}
  u64 E=strtoull(argv[3],0,10),M=strtoull(argv[5],0,10); double per=atof(argv[6]); u64 seed=strtoull(argv[7],0,10);
  u32 *pre=malloc(E*4),*post=malloc(E*4),*mv=malloc((M?M:1)*4),*post0;
  FILE*f=fopen(argv[1],"rb"); if(fread(pre,4,E,f)!=E)return 2; fclose(f);
  f=fopen(argv[2],"rb"); if(fread(post,4,E,f)!=E)return 2; fclose(f);
  f=fopen(argv[4],"rb"); if(fread(mv,4,M,f)!=M)return 2; fclose(f);
  post0=malloc(E*4); memcpy(post0,post,E*4);
  u64 sz=1; while(sz<E*2.5) sz<<=1; mask=sz-1; tab=malloc(sz*8); memset(tab,0xff,sz*8);
  for(u64 k=0;k<E;k++){ u64 q=key(pre[k],post[k]); if(has(q)){fprintf(stderr,"duplicate in input\n");return 3;} ins(q);}
  u64 s=seed; for(int i=0;i<4;i++)rs[i]=sm(&s);
  u64 total=M>1?(u64)(per*(double)M):0, acc=0;
  for(u64 t=0;t<total;t++){
    u64 k1=mv[rnd()%M],k2=mv[rnd()%M]; u32 a=pre[k1],b=post[k1],c=pre[k2],d=post[k2];
    if(k1==k2||a==c||b==d||a==b||c==d||a==d||c==b) continue;
    if(has(key(a,d))||has(key(c,b))) continue;
    del(key(a,b));del(key(c,d));ins(key(a,d));ins(key(c,b)); post[k1]=d;post[k2]=b; acc++;
  }
  u64 moved=0; for(u64 k=0;k<M;k++) moved+=(post[mv[k]]!=post0[mv[k]]);
  printf("movable %llu attempts %llu accepted %llu slots_changed %llu\n",(unsigned long long)M,(unsigned long long)total,(unsigned long long)acc,(unsigned long long)moved);
  f=fopen(argv[8],"wb"); fwrite(post,4,E,f); fclose(f); return 0; }
