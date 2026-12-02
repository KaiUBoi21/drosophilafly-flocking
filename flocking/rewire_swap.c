// Directed degree-preserving double-edge swaps on an edge list.
// Edge slot k holds (pre[k], post[k]); the weight of slot k never moves, so a swap
// (a->b),(c->d) -> (a->d),(c->b) is done by exchanging post[k1] and post[k2]:
// every neuron keeps its in- and out-degree and each weight travels with its edge.
// usage: rewire_swap pre.bin post.bin E attempts_per_edge seed out_post.bin
// Rejected: same slot, same source or target (no-op), existing self-loop in either slot,
// a proposal creating a self-loop, a proposal creating a duplicate edge.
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
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  u64 E=strtoull(argv[3],0,10); double per=atof(argv[4]); u64 seed=strtoull(argv[5],0,10);
  u32 *pre=malloc(E*4),*post=malloc(E*4),*post0;
  FILE*f=fopen(argv[1],"rb"); if(fread(pre,4,E,f)!=E)return 2; fclose(f);
  f=fopen(argv[2],"rb"); if(fread(post,4,E,f)!=E)return 2; fclose(f);
  post0=malloc(E*4); memcpy(post0,post,E*4);
  u64 sz=1; while(sz<E*2.5) sz<<=1; mask=sz-1; tab=malloc(sz*8); memset(tab,0xff,sz*8);
  for(u64 k=0;k<E;k++){ u64 q=key(pre[k],post[k]); if(has(q)){fprintf(stderr,"duplicate in input\n");return 3;} ins(q);}
  u64 s=seed; for(int i=0;i<4;i++)rs[i]=sm(&s);
  u64 total=(u64)(per*(double)E), acc=0,noop=0,selfl=0,newself=0,dup=0, ck=E, nextck=E;
  for(u64 t=1;t<=total;t++){
    u64 k1=rnd()%E,k2=rnd()%E; u32 a=pre[k1],b=post[k1],c=pre[k2],d=post[k2];
    if(k1==k2||a==c||b==d){noop++;}
    else if(a==b||c==d){selfl++;}
    else if(a==d||c==b){newself++;}
    else if(has(key(a,d))||has(key(c,b))){dup++;}
    else{ del(key(a,b));del(key(c,d));ins(key(a,d));ins(key(c,b)); post[k1]=d;post[k2]=b; acc++; }
    if(t==nextck){ u64 same=0; for(u64 k=0;k<E;k++) same+=(post[k]==post0[k]);
      printf("checkpoint attempts_per_edge %.1f accepted_per_edge %.3f slots_unchanged %.5f\n",(double)t/E,(double)acc/E,(double)same/E); fflush(stdout); nextck+=E; }
  }
  printf("done attempts %llu accepted %llu noop %llu existing_selfloop %llu new_selfloop %llu duplicate %llu accept_rate %.4f\n",
    (unsigned long long)total,(unsigned long long)acc,(unsigned long long)noop,(unsigned long long)selfl,(unsigned long long)newself,(unsigned long long)dup,(double)acc/total);
  f=fopen(argv[6],"wb"); fwrite(post,4,E,f); fclose(f); return 0; }
