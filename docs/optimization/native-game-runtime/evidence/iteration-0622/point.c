/* Test-only world and runner. Export value fields to the local comparison
 * process using a pipe. Never write map data to the evidence folder. */
#include <fcntl.h>
#include <io.h>
#include <stdio.h>
#include "v59/v59_internal.h"

static v59_world *fixture(void) {
    static v59_world w;
    static float planes[][4] = { {0.6f,0.8f,0,0} };
    static node nodes[] = { {{0,-1,-2}} };
    static node leaves[] = { {{0,0,0,3,0,3}}, {{0,0,3,3,3,3}} };
    static uint32_t br[] = {0,1,1,2,1,0}, sr[] = {0,1,2,2,0,1};
    static brush_plane sides[7];
    static brush b[] = {
        {4, {-10,-10,-10}, {10,10,10}, 6, sides},
        {1, {-10,-10,-10}, {10,10,10}, 7, sides},
        {8, {-32,-32,-32}, {32,32,32}, 6, sides}
    };
    static curve_plane p[2][6];
    static facet f[2];
    static triangle triangles[2];
    static surface s[3];
    int i,k;
    w.nmodels=1;w.nn=1;w.np=1;w.nl=2;w.nb=3;w.ns=3;w.nbr=6;w.nsr=6;
    w.nodes=nodes;w.leaves=leaves;w.planes=planes;w.brushrefs=br;w.surfacerefs=sr;
    w.brushes=b;w.surfaces=s;
    sides[6].n[0]=0.6f;sides[6].n[1]=0.8f;sides[6].d=1.6f;
    for(i=0;i<3;i++){
        s[i].contents=16u<<i;
        for(k=0;k<3;k++){
            s[i].bounds[k]=-8;s[i].bounds[3+k]=8;
        }
    }
    for(i=0;i<2;i++){
        curve *c=&s[i].c;
        c->np=6;c->planes=p[i];c->nf=1;c->facets=f+i;
        f[i].n=5;
        p[i][0].p[1]=i?0.6f:0;
        p[i][0].p[2]=i?0.8f:1;
        for(k=0;k<5;k++){
            f[i].planes[k]=k+1;
            p[i][k+1].p[3]=k<4?2.0f:4.0f;
            if(k<4)p[i][k+1].p[k/2]=(k%2)?-1.0f:1.0f;
            else{
                p[i][5].p[1]=-p[i][0].p[1];
                p[i][5].p[2]=-p[i][0].p[2];
            }
        }
        if(i){p[i][1].p[0]=-1;p[i][1].p[3]=-2;f[i].inward[0]=1;}
        for(k=0;k<6;k++){
            curve_plane *a=p[i]+k;
            a->signbits=(a->p[0]<0)+2*(a->p[1]<0)+4*(a->p[2]<0);
        }
    }
    s[2].type=1;s[2].m.nt=2;s[2].m.tri=triangles;
    for(i=0;i<2;i++){
        triangle *t=triangles+i;
        t->plane[2]=i?-1.0f:1.0f;t->plane[3]=i?2.0f:0.0f;
        t->bary[0][0]=0.125f;t->bary[0][3]=-0.25f;
        t->bary[1][1]=0.125f;t->bary[1][3]=-0.25f;
    }
    return &w;
}

static void sendValues(const void *p, size_t n) {
    if(n && fwrite(p,1,n,stdout)!=n) exit(9);
}
static void geometry(const v59_world *w) {
    int i,j;
    const int counts[]={w->nb,w->ns,w->np,w->nn,w->nl,w->nbr,w->nsr,w->nmodels};
    sendValues(counts,sizeof(counts));
    sendValues(w->planes,w->np*16u);
    sendValues(w->nodes,w->nn*sizeof(node));
    sendValues(w->leaves,w->nl*sizeof(node));
    sendValues(w->brushrefs,w->nbr*4u);
    sendValues(w->surfacerefs,w->nsr*4u);
    if(w->models)sendValues(w->models,w->nmodels*sizeof(model));
    else{model empty={0};sendValues(&empty,sizeof(empty));}
    for(i=0;i<w->nb;i++){
        const brush *b=w->brushes+i;
        sendValues(&b->contents,4);sendValues(b->mins,12);sendValues(b->maxs,12);
        sendValues(&b->n,4);
        for(j=6;j<b->n;j++){
            sendValues(b->planes[j].n,12);sendValues(&b->planes[j].d,4);
        }
    }
    for(i=0;i<w->ns;i++){
        const surface *s=w->surfaces+i;
        sendValues(&s->type,4);sendValues(&s->contents,4);sendValues(s->bounds,24);
        if(s->type){
            sendValues(&s->m.nt,4);sendValues(&s->m.down,4);
            sendValues(s->m.tri,s->m.nt*sizeof(triangle));
        }else{
            sendValues(&s->c.np,4);sendValues(&s->c.nf,4);
            sendValues(s->c.planes,s->c.np*sizeof(curve_plane));
            sendValues(s->c.facets,s->c.nf*sizeof(facet));
        }
    }
}

static unsigned char *read_map(const char *path, size_t *size) {
    FILE *file;
    long length;
    unsigned char *memory;
    if (fopen_s(&file, path, "rb") != 0)
        return NULL;
    if (fseek(file, 0, SEEK_END) != 0 || (length = ftell(file)) <= 0 ||
        fseek(file, 0, SEEK_SET) != 0) {
        fclose(file);
        return NULL;
    }
    memory = malloc((size_t)length);
    if (memory && fread(memory, 1, (size_t)length, file) != (size_t)length) {
        free(memory);
        memory = NULL;
    }
    fclose(file);
    if (memory)
        *size = (size_t)length;
    return memory;
}


typedef struct { int previous; uint32_t mask; float start[3], end[3]; } Input;
#ifndef ONLY_OLD
static int controls(v59_context *c) {
    int out=603;
    float a[3]={0},b[3]={1,2,3},nonfinite[3]={0};
    unsigned bits=0x7fc00000u;
    unsigned short initial, changed=0x077f, actual;
    unsigned mx, newMx=0x5f80, observed;
    memcpy(nonfinite,&bits,4);
#define REJECT(call) if((call)||out!=603)return 0
    REJECT(v59_point_sight(NULL,a,b,1,1,&out));
    REJECT(v59_point_sight(c,NULL,b,1,1,&out));
    REJECT(v59_point_sight(c,a,NULL,1,1,&out));
    REJECT(v59_point_sight(c,a,b,1,1,NULL));
    REJECT(v59_point_sight(c,a,nonfinite,1,1,&out));
    bits=0x7f800000u;memcpy(nonfinite,&bits,4);
    REJECT(v59_point_sight(c,nonfinite,b,1,1,&out));
    bits=1;memcpy(nonfinite,&bits,4);
    REJECT(v59_point_sight(c,nonfinite,b,1,1,&out));
    nonfinite[0]=1000001.0f;
    REJECT(v59_point_sight(c,a,nonfinite,1,1,&out));
    REJECT(v59_point_sight(c,a,b,1,1,(int*)a));
    REJECT(v59_point_sight(c,a,b,1,1,(int*)(b+2)));
    REJECT(v59_point_sight(c,a,b,1,1,(int*)c));
    REJECT(v59_box_sight(c,a,b,a,a,a,1,0,&out));
    REJECT(v59_path_sight(c,a,b,a,a,a,1,0,&out));
#undef REJECT
    __asm fnstcw initial
    __asm stmxcsr mx
    __asm fldcw changed
    __asm ldmxcsr newMx
    if(!v59_point_sight(c,a,b,0,0,&out)||out!=0)return 0;
    __asm fnstcw actual
    __asm stmxcsr observed
    __asm fldcw initial
    __asm ldmxcsr mx
    return changed==actual && observed==newMx && a[0]==0 && b[2]==3;
}
#endif
static int vectors(v59_context *c, int regression){
    Input q;
    int out[2];
    const float mn[3]={-1,-1,-1},mx[3]={1,1,5},zero[3]={0};
    const float amin[3]={-15,-15,17},amax[3]={15,15,72};
    size_t i;
#ifndef ONLY_OLD
    if(!controls(c))return 5;
#endif
    while((i=fread(&q,1,sizeof(q),stdin))!=0) {
        if(i!=sizeof(q))return 6;
        out[0]=out[1]=-999;
        if(regression){
            if(!v59_box_sight(c,q.start,q.end,mn,mx,zero,0x0280e091u,0,out)||
               !v59_path_sight(c,q.start,q.end,amin,amax,zero,0x02820011u,0,out+1))return 7;
            sendValues(out,sizeof(out));
        }else{
#ifndef ONLY_OLD
            if(!v59_point_sight(c,q.start,q.end,q.mask,q.previous,out)||out[0]<0||
               out[0]>c->w->nb+c->w->ns)return 8;
            sendValues(out,4);
#else
            return 10;
#endif
        }
    }
    return ferror(stdin)?11:0;
}
int main(int argc,char **argv){
    v59_world *w;
    v59_context *c;
    int rc=0,local;
    if(argc!=3||_setmode(_fileno(stdout),_O_BINARY)<0||_setmode(_fileno(stdin),_O_BINARY)<0)return 1;
    local=!strcmp(argv[1],"fixture");
    if(local)w=fixture();
    else{
        char error[512]={0};
        size_t bytes;
        unsigned char *p=read_map(argv[1],&bytes);
        if(!p)return 2;
        w=v59_load(p,bytes,error,sizeof(error));
        free(p);
        if(!w){fprintf(stderr,"%s\n",error);return 3;}
    }
    c=v59_context_create(w);
    if(!c)rc=4;
    else if(!strcmp(argv[2],"geometry"))geometry(w);
    else rc=vectors(c,!strcmp(argv[2],"regression"));
    v59_context_free(c);
    if(!local)v59_free(w);
    return rc;
}
