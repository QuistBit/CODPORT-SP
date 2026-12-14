#include "gsc_fixture.c"
#include <assert.h>

void compareDefinitions(void){
    static GscProgram program;
    static AnimationNamespace space;
    static DynamicTreeWork work[GSC_ANIMATION_CATALOG_CAPACITY+1];
    static DynamicTreeDefinition result;
    DynamicActorIndex a={0};
    char data[4096],msg[160];
    int i,check,n,ordinal,bytes,j;
    FILE *f=fopen("../iteration-0408/inputs.txt","rb");
    assert(f);
    space.program=&program;
    for(i=0;fscanf(f,"%d%d",&check,&n)==2;++i){
        GscAnimationCatalog *catalog;
        space.entry_count=space.atom_count=n;
        for(j=0;j<n;++j){
            assert(fscanf(f,"%d",&ordinal)==1);
            space.entries[j].declaration.ordinal=ordinal;
            space.atoms[j].kind=V_NAMESPACED_ANIMATION;
            space.atoms[j].object=j+1;
        }
        assert(fscanf(f,"%d",&bytes)==1&&bytes>0&&bytes<sizeof(data)&&fgetc(f)=='\n');
        assert(fread(data,1,bytes,f)==bytes);
        catalog=gsc_animation_catalog_parse("test",data,bytes,msg,sizeof(msg));
        assert(catalog&&dynamic_actor_begin(&a,catalog->count));
        assert(dynamic_tree_compile(catalog,&space,0,check,work,&result,&a));
        a.definition=result.identity=i+1;
        unsigned active=0,implicit=0;
        printf("reference %d",i);
        for(unsigned k=1;k<result.count;k++){
            uint16_t *pair=a.cells+a.stride+2*k;
            unsigned src=pair[0],parent=pair[1];
            assert(parent<k&&src);
            if(src==TREE_VOID||src==TREE_VOID_LOOP){
                ++implicit;assert(!dynamic_actor_lookup(&a,&result,src,0));
            }else{
                ++active;assert(src<=catalog->count);
                unsigned p=catalog->entries[src-1].parent;
                assert(dynamic_actor_lookup(&a,&result,src,p)==k);
                assert(!dynamic_actor_lookup(&a,&result,src,p+1));
                ++a.definition;assert(!dynamic_actor_lookup(&a,&result,src,p));--a.definition;
                pair[0]=0;assert(!dynamic_actor_lookup(&a,&result,src,p));pair[0]=(uint16_t)src;
            }
            if(result.count<=DYNAMIC_TREE_MAX)assert(result.rows[k].ordinal==src&&result.rows[k].parent==parent);
            printf(" %u/%u",src,parent);
        }
        if(result.count>DYNAMIC_TREE_MAX){
            DynamicTreeNode empty={0};
            for(j=0;j<DYNAMIC_TREE_MAX;j++)assert(!memcmp(&empty,result.rows+j,sizeof(empty)));
        }
        unsigned excluded=0;
        for(unsigned k=1;k<=catalog->count;k++){
            if(!a.cells[k]){++excluded;assert(!dynamic_actor_lookup(&a,&result,k,catalog->entries[k-1].parent));}
        }
        assert(active+excluded==catalog->count&&active+implicit+1==result.count);
        printf(" excluded=%u\n",excluded);
        dynamic_actor_release(&a);
        assert(!a.cells&&!a.stride&&!a.definition&&!dynamic_actor_lookup(&a,&result,1,0));
        gsc_animation_catalog_free(catalog);
    }
    assert(feof(f)&&i==16);
    fclose(f);
}
static uint64_t previousIdentity;
unsigned readDefinition(GscRuntime*r,int wide,int mode){
    AnimationNamespace*s=&r->animation_namespace;
    DynamicActorIndex*a=&s->actorIndex;
    DynamicTreeDefinition*d=&s->catalogs[0].definition;
    unsigned src=273;
    assert(a->cells&&a->stride==2078&&a->definition==d->identity&&d->identity>previousIdentity);
    assert(runtime_private_overlap(r,a->cells,1)&&runtime_private_overlap(r,a->cells+5*a->stride-1,2));
    previousIdentity=d->identity;
    assert((d->count>32)==wide);
    if(!mode)assert(d->count==(wide?50:4));
    unsigned k=a->cells[src];
    assert(k<d->count);
    if(mode){
        assert(k&&k!=src);
        unsigned p=a->cells[a->stride+2*k+1];
        assert(dynamic_actor_lookup(a,d,src,a->cells[a->stride+2*p])==k);
    }else assert(!k);
    return k;
}
void retireDefinition(GscRuntime*r){
    ++r->animation_namespace.actorIndex.definition;
}
