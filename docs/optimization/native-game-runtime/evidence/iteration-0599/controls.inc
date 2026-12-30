#if CANDIDATE
/* Isolated lifetime checks after a completed Session advance. Output
 * pointers are genuine owned structures, the backend is a local observer. */
static int fault,checks,sent;
static int permit(void *p) {
    ++checks;
    return fault!=12 || checks!=2;
}
static int isolated(void *user,const char *name,int now,GscWeaponClassnameResult *out,
    char *e,size_t c,int (*cur)(void *),void *cookie) {
    GscSession *s=user;
    CHECK(now==physical && !strcmp(name,tag));
    ++sent;
    out->defined=1;
    strcpy(out->classname,"class_probe");
    switch(fault){
    case 1:s->abort_requested=1;break;
    case 2:s->view.session_id++;break;
    case 3:s->view.logical_ms--;break;
    case 4:s->view.last_host_ms--;break;
    case 5:s->view.origin_host_ms++;break;
    case 6:s->weapon_classname.user=NULL;break;
    case 7:s->weapon_classname_host_time=0;break;
    case 8:s->weapon_classname.query=NULL;break;
    case 9:s->runtime=NULL;break;
    case 10:s->busy=0;break;
    case 11:s->view.session_id++;CHECK(!cur(cookie));s->view.session_id--;break;
    case 13:((char*)name)[0]='!';break;
    case 14:s->weapon_classname_enabled=0;break;
    case 15:return -1;
    }
    return 1;
}
static int controls(GscSession*s) {
    GscWeaponClassnameHost before=s->weapon_classname;
    int passed=0;
    CHECK(!s->busy&&s->view.logical_ms==100&&s->view.last_host_ms==physical);
    for(fault=0;fault<=18;++fault){
        GscRuntime *runtime=s->runtime;
        uint64_t id=s->view.session_id;
        char e[256]={0};int now=logical-(fault==16),ok;
        GscWeaponClassnameResult x,y;
        memset(&x,0x33,sizeof(x));memcpy(&y,&x,sizeof(x));
        sent=checks=0;
        s->busy=1;s->weapon_classname=(GscWeaponClassnameHost){s,isolated};
        if(fault==17)s->view.last_host_ms=-1;
        if(fault==18){
            s->view.origin_host_ms+=4294967296LL;
            s->view.last_host_ms+=4294967296LL;
        }
        ok=session_weapon_classname(s,tag,now,&x,e,sizeof(e),permit,s);
        CHECK(sent==(fault<16)&&ok==!fault);
        if(fault){CHECK(!memcmp(&x,&y,sizeof(x)));++passed;}
        else CHECK(x.defined==1&&!strcmp(x.classname,"class_probe"));
        s->runtime=runtime;s->view.session_id=id;s->abort_requested=s->busy=0;
        s->view.logical_ms=logical;s->view.last_host_ms=physical;s->view.origin_host_ms=origin;
        s->weapon_classname_enabled=s->weapon_classname_host_time=1;s->weapon_classname=before;
    }
    printf("vm=%d isolated positive=1 refused=%d invalid_publications=0\n",backend,passed);
    return passed==18;
}
#endif
