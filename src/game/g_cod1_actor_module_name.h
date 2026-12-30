/* Server-private actor classname -> canonical VFS module identity.
 * Raw classname/declaration snapshots and all owner fences remain separate. */
#ifndef G_COD1_ACTOR_MODULE_NAME_H
#define G_COD1_ACTOR_MODULE_NAME_H
#include <stddef.h>
#include <string.h>
static int C1ActorModuleName(const char *classname,char *out,size_t capacity){
 char module[128];size_t n;unsigned char c;
 if(!classname||!out||strncmp(classname,"actor_",6))return 0;
 memcpy(module,"aitype/",7);
 for(n=0;;++n){
  c=(unsigned char)classname[6+n];
  if(!c)break;
  if(n>=120)return 0;
  if(c>='A'&&c<='Z')c=(unsigned char)(c+'a'-'A');
  if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'))return 0;
  module[7+n]=(char)c;
 }
 if(!n||capacity<8+n)return 0;
 module[7+n]=0;memcpy(out,module,8+n);return 1;
}
#endif
