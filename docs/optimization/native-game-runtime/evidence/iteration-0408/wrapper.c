/* Test-only access to the actual compiler after binding controlled references. */
#include "gsc_fixture.c"
#include <assert.h>
void compareDefinitions(void){
    static GscProgram program;
    static AnimationNamespace space;
    static DynamicTreeWork work[GSC_ANIMATION_CATALOG_CAPACITY+1];
    static DynamicTreeDefinition result;
    char data[4096],msg[160];
    int i,check,n,ordinal,bytes,j;
    FILE *f=fopen("inputs.txt","rb");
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
        assert(catalog);
        assert(dynamic_tree_compile(catalog,&space,0,check,work,&result));
        printf("case %d nodes %u",i,result.count);
        for(j=0;j<DYNAMIC_TREE_MAX;++j){
            DynamicTreeNode a=result.rows[j];
            if(result.count>DYNAMIC_TREE_MAX||j>=(int)result.count){
                assert(!a.ordinal&&!a.parent&&!a.first&&!a.children);
                continue;
            }
            printf(" %u/%u/%u/%u",a.ordinal,a.parent,a.first,a.children);
        }
        printf("\n");
        gsc_animation_catalog_free(catalog);
    }
    assert(feof(f)&&i==16);
    fclose(f);
    printf("layout=%u work=%u request=%u\n",(unsigned)sizeof(result),(unsigned)sizeof(work[0]),(unsigned)sizeof(GscEntityTreeRequest));
}
