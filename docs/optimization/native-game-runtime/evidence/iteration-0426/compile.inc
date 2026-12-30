/* Real compile/link after source storage has been returned and overwritten. */
extern int (*bankCertificate(void))(uint64_t);
GscSession*compileBank(uint64_t *id){
 GscSessionMapAnimationSelection selection={0};
 GscPlayerNativeHost p={NULL,player};
 GscSession*s=make();CHECK(s);
 CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 selection.map_certificate.receipt=77;selection.map_certificate.current=bankCertificate();
 CHECK(gsc_session_select_root_map(s,&selection.map_certificate,error,sizeof(error)));
 CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
 selection.names.count=2;
 strcpy(selection.names.names[1],"generic_human");strcpy(selection.names.names[0],"animation_rig_parachute");
 for(int j=0;j<2;j++){
  unsigned char*tmp=malloc(100000);CHECK(tmp);
  FILE*f=fopen(j?"../iteration-0418/human.atr":"../iteration-0418/other.atr","rb");CHECK(f);
  selection.catalogs[j].atr_size=fread(tmp,1,100000,f);CHECK(feof(f));fclose(f);
  selection.catalogs[j].atr_bytes=tmp;
 }
 CHECK(gsc_session_select_map_animation_namespace(s,&selection,error,sizeof(error)));
 for(int j=0;j<2;j++){
  memset((void*)selection.catalogs[j].atr_bytes,0xcd,selection.catalogs[j].atr_size);
  free((void*)selection.catalogs[j].atr_bytes);
 }
 strcpy(source,"#using_animtree(\"generic_human\");\nmain(){wait 0.05;}");
 CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,id,error,sizeof(error)));
 CHECK(*id&&!s->runtime&&s->view.state==GSC_SESSION_COMPILED&&reads==releases);
 return s;
}
void replaceBank(GscSession*s,uint64_t*id){
 uint64_t old=*id,token=gsc_program_identity(s->program);
 CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,id,error,sizeof(error)));
 CHECK(*id!=old&&gsc_program_identity(s->program)!=token);
}
int alternate(uint64_t v){return v==77;}
void wrongMap(GscSession*s,uint64_t id,uint64_t token,size_t n){
 GscMapExecutionCertificate m={77,alternate};
 CHECK(!gsc_session_copy_prepared_actor_catalog(s,id,token,m,n));
 m.current=bankCertificate();m.receipt=78;
 CHECK(!gsc_session_copy_prepared_actor_catalog(s,id,token,m,n));
 m.receipt=77;
 CHECK(!gsc_session_copy_prepared_actor_catalog(s,id,token,m,n-1));
 CHECK(!gsc_session_copy_prepared_actor_catalog(s,id,token+1,m,n));
 CHECK(!gsc_session_copy_prepared_actor_catalog(s,id+1,token,m,n));
}
