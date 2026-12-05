/* Transient original VFS DATA intake. Session owns all parsed declarations
 * before its first certificate callback; no raw bank or clip grant survives. */
#include "../cod1_gsc/gsc_declaration_namespace.h"
static int GscTestDeclarationOptionAllowed(char*error,size_t size){
 char raw[C1DT45_READ_CAPACITY];GscSession*session=gscTestSession;
 uint64_t epoch=G_Cod1EntityMapEpoch(),id=gscTestId;int mode=gscTestEntityMode,preparing=gscTestPreparingEarly;
 if(preparing&&mode==43&&GscTestEarlyCurrent())return 1;
 if(preparing)goto refused;
 memset(raw,0xff,sizeof(raw));GscConfigString47(C1CP47_K_DECLARATION_TREES,raw,sizeof(raw));
 if(!gscTestBusy||gscTestStopRequested||session!=gscTestSession||epoch!=G_Cod1EntityMapEpoch()||id!=gscTestId||
    mode!=gscTestEntityMode||preparing!=gscTestPreparingEarly||!memchr(raw,0,sizeof(raw))||raw[0])goto refused;
 return 1;
refused:GscTestError(error,size,"declaration trees require unchanged genuine early mode43 configuration");return 0;
}
typedef struct {
 GscSession*session;uint64_t epoch,receipt,id;void*user;int(*current)(void*,uint64_t,uint64_t);
 int now,count;
} GscDeclarationSelectionSeal;
static int GscDeclarationSelectionScope(const GscDeclarationSelectionSeal*c){
 return gscTestBusy&&!gscTestStopRequested&&c->session&&c->session==gscTestSession&&c->id==gscTestId&&
  gscTestPreparingEarly&&gscTestEntityMode==43&&level.spawning&&!level.restarted&&g_gametype.integer==GT_SINGLE_PLAYER&&
  c->epoch&&c->epoch==G_Cod1EntityMapEpoch()&&c->epoch==gscTestMapEpoch&&c->epoch==gscTestEarlyProgram.epoch&&
  c->receipt&&c->receipt==gscTestEarlyProgram.receipt&&c->user==gscTestEarlyProgram.user&&c->current==gscTestEarlyProgram.current&&
  gscTestEarlyProgram.attempted&&!gscTestEarlyProgram.prepared&&!gscTestEarlyProgram.consumed&&!gscTestEarlyProgram.cancelled&&
  c->now==level.time&&c->count==level.num_entities;
}
static int GscDeclarationSelectionCurrent(const GscDeclarationSelectionSeal*c){
 return GscDeclarationSelectionScope(c)&&GscCampaignProgramCurrent(c->epoch)&&GscDeclarationSelectionScope(c);
}
static void GscDeclarationSelectionCapture(GscDeclarationSelectionSeal*c){
 c->session=gscTestSession;c->epoch=G_Cod1EntityMapEpoch();c->receipt=gscTestEarlyProgram.receipt;
 c->id=gscTestId;c->user=gscTestEarlyProgram.user;c->current=gscTestEarlyProgram.current;
 c->now=level.time;c->count=level.num_entities;
}
/* Session requests canonical tree names after linking. The user identity is
 * the selected Session, not a mutable global provider bank. No borrowed file
 * handle survives read; the captured release owns the returned allocation
 * even if its map/configuration retires before Session can copy the bytes. */
static int GscTestRequiredDeclarationRead(void*user,const char*tree,GscSessionSource*out,char*error,size_t size){
 GscDeclarationSelectionSeal seal;fileHandle_t file=0;void*bytes=NULL;
 char name[64],path[96];size_t n;int length,got,ok=0;
 if(!out)return 0;memset(out,0,sizeof(*out));
 GscDeclarationSelectionCapture(&seal);
 if(user!=seal.session||!C1DT45_Automatic(gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees))||
    !GscDeclarationSelectionCurrent(&seal))goto retired;
 if(!tree){GscTestError(error,size,"required declaration tree is missing");goto done;}
 for(n=0;n<sizeof(name)&&tree[n];n++){
  unsigned char c=(unsigned char)tree[n];
  if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'))break;
  name[n]=(char)c;
 }
 if(!n||n==sizeof(name)||tree[n]){GscTestError(error,size,"required declaration tree is not canonical");goto done;}
 name[n]=0;Com_sprintf(path,sizeof(path),"animtrees/%s.atr",name);
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 length=trap_FS_FOpenFile(path,&file,FS_READ);
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 if(length<=0||length>131072||!file){GscTestError(error,size,"required ATR is missing, empty or above131072 bytes");goto done;}
 bytes=COD1_GSC_VFS_CALLOC((size_t)length,1);
 if(!bytes){GscTestError(error,size,"required ATR allocation failed");goto done;}
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 got=trap_FS_ReadCount(bytes,length,file);
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 trap_FS_FCloseFile(file);file=0;
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 if(got!=length){GscTestError(error,size,"required ATR full VFS read refused");goto done;}
 G_Printf("[NGR72] REQUIRED_RESOURCE tree=%s bytes=%u fnv=%08x\n",name,(unsigned)length,GscTestAnimationNamespaceHash(bytes,(size_t)length));
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 out->data=bytes;out->size=(size_t)length;out->token=bytes;bytes=NULL;ok=1;goto done;
retired:GscTestError(error,size,"required declaration VFS owner or configuration retired");
done:if(file)trap_FS_FCloseFile(file);COD1_GSC_VFS_FREE(bytes);return ok;
}
static void GscTestRequiredDeclarationRelease(void*user,const GscSessionSource*source){
 (void)user;if(source)COD1_GSC_VFS_FREE(source->token);
}
static int GscTestSelectRequiredDeclarations(const GscDeclarationSelectionSeal*seal,char*error,size_t size){
 GscDeclarationNamespaceProvider provider;int accepted;
 memset(&provider,0,sizeof(provider));provider.user=seal->session;
 provider.read=GscTestRequiredDeclarationRead;provider.release=GscTestRequiredDeclarationRelease;
 provider.certificate.receipt=seal->epoch;provider.certificate.current=GscCampaignProgramCurrent;
 if(!GscDeclarationSelectionCurrent(seal))return 0;
 accepted=gsc_session_select_required_declarations(seal->session,&provider,error,size);
 if(!GscDeclarationSelectionCurrent(seal)||accepted!=1||!GscTestSelectDeclarationLength(error,size)||!GscDeclarationSelectionCurrent(seal))return 0;
 G_Printf("[NGR72] REQUIRED_PROVIDER selected=1 epoch=%llu receipt=%llu early=1 catalogs_pending=1\n",(unsigned long long)seal->epoch,(unsigned long long)seal->receipt);
 return GscDeclarationSelectionCurrent(seal);
}
static int GscTestSelectDeclarationNamespace(char*error,size_t size){
 GscDeclarationSelectionSeal seal;GscSessionMapAnimationSelection selection;
 void*bytes[GSC_MAP_ANIMATION_CATALOGS]={0};uint32_t hashes[GSC_MAP_ANIMATION_CATALOGS]={0};
 fileHandle_t file=0;char path[96];int length,got,accepted,ok=0;unsigned i;
 if(!gscTestPreparingEarly||gscTestEntityMode!=43)return GscTestDeclarationOptionAllowed(error,size);
 memset(&selection,0,sizeof(selection));GscDeclarationSelectionCapture(&seal);
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 if(C1DT45_Automatic(gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees)))
  return GscTestSelectRequiredDeclarations(&seal,error,size);
 if(!C1DT45_Parse(gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees),&selection.names))goto retired;
 if(!selection.names.count)return 1;
 selection.map_certificate.receipt=seal.epoch;selection.map_certificate.current=GscCampaignProgramCurrent;
 for(i=0;i<selection.names.count;i++){
  Com_sprintf(path,sizeof(path),"animtrees/%s.atr",selection.names.names[i]);
  if(!GscDeclarationSelectionCurrent(&seal))goto retired;
  length=trap_FS_FOpenFile(path,&file,FS_READ);
  if(!GscDeclarationSelectionCurrent(&seal))goto retired;
  if(length<=0||length>131072||!file){GscTestError(error,size,"declaration ATR is missing, empty or above131072 bytes");goto done;}
  bytes[i]=COD1_GSC_VFS_CALLOC((size_t)length,1);if(!bytes[i]){GscTestError(error,size,"declaration ATR allocation failed");goto done;}
  if(!GscDeclarationSelectionCurrent(&seal))goto retired;
  got=trap_FS_ReadCount(bytes[i],length,file);
  if(!GscDeclarationSelectionCurrent(&seal))goto retired;
  trap_FS_FCloseFile(file);file=0;
  if(!GscDeclarationSelectionCurrent(&seal))goto retired;
  if(got!=length){GscTestError(error,size,"declaration ATR full VFS read refused");goto done;}
  selection.catalogs[i].atr_bytes=bytes[i];selection.catalogs[i].atr_size=(size_t)length;
  hashes[i]=GscTestAnimationNamespaceHash(bytes[i],(size_t)length);
 }
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 accepted=gsc_session_select_declaration_namespace(seal.session,&selection,error,size);
 if(!GscDeclarationSelectionCurrent(&seal))goto retired;
 if(accepted!=1||!GscTestSelectDeclarationLength(error,size)||!GscDeclarationSelectionCurrent(&seal))goto done;ok=1;goto done;
retired:GscTestError(error,size,"declaration namespace owner or captured configuration retired");
done:
 /* Closing our acquired handle is mandatory even after its map scope retires. */
 if(file){trap_FS_FCloseFile(file);file=0;}
 for(i=0;i<GSC_MAP_ANIMATION_CATALOGS;i++)COD1_GSC_VFS_FREE(bytes[i]);
 if(!ok)return 0;
 for(i=0;i<selection.names.count;i++){
  if(!GscDeclarationSelectionCurrent(&seal))goto retired_after_cleanup;
  G_Printf("[NGR45] DECLARATION_RESOURCE tree=%s bytes=%u fnv=%08x\n",selection.names.names[i],(unsigned)selection.catalogs[i].atr_size,hashes[i]);
 }
 if(!GscDeclarationSelectionCurrent(&seal))goto retired_after_cleanup;
 G_Printf("[NGR45] DECLARATION_NAMESPACE selected=1 catalogs=%u epoch=%llu receipt=%llu early=1\n",selection.names.count,(unsigned long long)seal.epoch,(unsigned long long)seal.receipt);
 if(GscDeclarationSelectionCurrent(&seal))return 1;
retired_after_cleanup:GscTestError(error,size,"declaration namespace owner retired after selection");return 0;
}
