/* Compare every sorted byte and authored ID with original GAME, not just
 * the subset of nodes used as script arguments. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_node_keys_data.h"
static unsigned char rows[2048*116],map[2048*2],expected[2048*118];
static int compare(const char*name){
 char path[128];
 snprintf(path,sizeof(path),"%s.bin",name);FILE*f=fopen(path,"rb");assert(f);
 size_t n=fread(rows,1,sizeof(rows),f);assert(fgetc(f)==EOF&&n&&n%116==0);fclose(f);
 unsigned count=(unsigned)(n/116);
 snprintf(path,sizeof(path),"%s.sorted",name);f=fopen(path,"rb");assert(f);
 assert(fread(expected,1,n+count*2,f)==n+count*2&&fgetc(f)==EOF);fclose(f);
 C1NAV14_KeysResult r;
 memset(map,0xff,sizeof(map));
 assert(C1NAV14_NodeKeys(rows,n,count,map,2*count,0,&r));
 assert(!r.status&&!r.invalidInPrefix&&!r.invalidFlag&&r.activePrefix<=count);
 assert(!memcmp(rows,expected,n)&&!memcmp(map,expected+n,2*count));
 for(unsigned i=0;i<count;i++){
    unsigned k=C1NAV14_SortU16(map+i*2);
    assert(k<count&&C1NAV14_Key(rows,k,0x28)==i);
    assert((k<r.activePrefix)==(C1NAV14_SortS16(C1NAV14_Key(rows,k,0x50))>0));
 }
 printf("%s %u %u %u %u\n",name,count,r.activePrefix,(unsigned)n,count*2);
 return (int)count;
}
int main(int argc,char**argv){
 int total=0;
 for(int i=1;i<argc;i++)total+=compare(argv[i]);
 assert(argc==8&&total==8680);return 0;
}
