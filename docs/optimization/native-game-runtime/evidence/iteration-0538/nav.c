/* Independent x86 decode of the actual local BSP navigation lumps. */
#include "g_cod1_node_v7.h"
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
static void run(const unsigned char*data,uint32_t len,uint32_t count,unsigned ordinal){
    C1NAV14_V7Layout layout=C1NAV14_V7Inspect(data,len,count);
    assert(!C1NAV14_V7Inspect(data,len,0).valid);
    unsigned tag=0,negative=0;
    if(layout.valid){
        const unsigned n=layout.nodes;
        C1NAV14_V7NodeData*rows=calloc(n,sizeof(*rows));
        C1NAV14_V7LinkData*links=calloc(layout.links+1,sizeof(*links));
        unsigned char*vis=calloc(layout.visibilityBytes+1,1);
        assert(rows&&links&&vis&&n==count);
        assert(!C1NAV14_V7Inspect(data,len,count+1).valid);
        assert(!C1NAV14_V7Inspect(data,layout.consumed-1,n).valid);
        rows[0].first=12345;
        assert(!C1NAV14_V7Decode(data,len,n,rows,n-1,links,layout.links,vis,layout.visibilityBytes));
        if(layout.visibilityBytes)assert(!C1NAV14_V7Decode(data,len,n,rows,n,links,layout.links,(unsigned char*)rows,layout.visibilityBytes));
        if(n>1){
            assert(!C1NAV14_V7Decode(data,len,n,rows,n,links,layout.links,vis,layout.visibilityBytes-1));
            assert(rows[0].first==12345);
            negative=5;
        }else negative=3;
        assert(C1NAV14_V7Decode(data,len,n,rows,n,links,layout.links,vis,layout.visibilityBytes));
        unsigned cursor=0;
        for(unsigned i=0;i<n;++i){
            assert(rows[i].first==cursor);
            for(unsigned j=0;j<rows[i].count;++j){
                assert(cursor<layout.links&&links[cursor].target<n);
                ++cursor;
            }
        }
        assert(cursor==layout.links);
        tag=2166136261u;
        for(unsigned i=0;i<layout.visibilityBytes;i++)tag=(tag^vis[i])*16777619u;
        free(vis);free(rows);free(links);
    }
    printf("id=%u nodes=%u bytes=%u valid=%d edges=%u offset=%u consumed=%u visibility=%u tag=%u negative=%u\n",
        ordinal,count,len,layout.valid,layout.links,(unsigned)layout.visibilityOffset,(unsigned)layout.consumed,
        (unsigned)layout.visibilityBytes,tag,negative);
}
int main(void){
    FILE*f=fopen("input.bin","rb");assert(f);
    for(unsigned i=0;i<33;i++){
        uint32_t nodes=0,len=0;
        assert(fread(&nodes,sizeof(nodes),1,f)==1&&fread(&len,sizeof(len),1,f)==1);
        unsigned char*data=malloc((size_t)len+1);
        assert(data&&fread(data,1,len,f)==len);
        run(data,len,nodes,i);
        free(data);
    }
    assert(fgetc(f)==EOF);fclose(f);puts("PASS 33");return 0;
}
