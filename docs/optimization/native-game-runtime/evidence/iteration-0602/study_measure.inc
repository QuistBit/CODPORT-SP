static int readBoth(C1NPPrepared*p){
    return gsc_session_postcohort_graph_current(owner,41,917)&&
           Cod1NodePreparedPostCohortCurrent(p,owner,41,917);
}
static void duplicateRefs(C1NPPrepared*p,int count,int refs){
    unsigned i;free(p->scripts);
    p->count=cod1NodeCount=count;p->scripts=calloc(count,sizeof(*p->scripts));assert(p->scripts);
    for(i=0;i<(unsigned)refs;i++){
        unsigned pos=(unsigned)((count-1)*i/(refs>1?refs-1:1));
        p->scripts[pos].cache=8;p->scripts[pos].entry=1;
    }
}
static void cost(int fields,int count,int refs,int repetitions){
    int i;C1NPPrepared*p;
    init(111);bind(fields);p=cod1GraphPrepared;
    duplicateRefs(p,count,refs);
    assert(readBoth(p));zeroVisits();
    printf("fields=%d nodes=%d refs=%d pairs=%d storage=%llu tasks=%llu ",
        fields,count,refs,repetitions,readStorage(),readTasks());
    startBench();
    for(i=0;i<repetitions;i++){assert(readBoth(p));assert(readBoth(p));}
    finishBench();
    printf("complete_calls=%llu\n",readVisits());
    assert(readVisits()%repetitions==0);
    if(refs>1){
        p->scripts[count-1].entry=2;assert(!readBoth(p));p->scripts[count-1].entry=1;
        p->scripts[count-1].cache=7;assert(!readBoth(p));p->scripts[count-1].cache=8;
        assert(readBoth(p));
    }
    unbind();G_Cod1NodeGraphStageClear();
}
static void extraChecks(void){
    int kind,j;unsigned old=0;
    for(kind=1;kind<=5;kind++)for(j=0;j<=1;j++){
        init(125+kind*2+j);bind(256);foreign(kind,j);zeroVisits();
        if(j)assert(!gsc_session_postcohort_graph_current(owner,41,917));
        else if(kind==4)assert(gsc_session_postcohort_graph_current(owner,41,917));
        else assert(readBoth(cod1GraphPrepared));
        printf("callback=%d changes=%d invoked=%u visits=%llu\n",kind,j,externalCount(),readVisits());
        assert(externalCount()>0);
        unbind();G_Cod1NodeGraphStageClear();old++;
    }
    assert(old==10);
}
int main(int argc,char**argv){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);dllEntry(service);
    assert(argc==4);
    if(!strcmp(argv[3],"short")||!strcmp(argv[3],"time")){
        int n=!strcmp(argv[3],"short")?1:24;
        if(n==1){cost(256,5,0,1);cost(256,5,1,1);cost(8192,2048,8,1);}
        cost(512,1057,8,n);
        return 0;
    }
    assert(!strcmp(argv[3],"correct"));pairs();
    expected=fopen(argv[2],"rb");calls=fopen(argv[1],"wb");assert(expected&&calls);
    for(mode=0;mode<5;mode++)run(mode);
    assert(fgetc(expected)==EOF&&!ferror(expected));fclose(expected);fclose(calls);
    mode=2;
    for(mutation=1;mutation<=75;mutation++)run(4+mutation);
    assert(states==35&&bad==75);
    mutation=0;extraChecks();
    puts("PASS states=35 calls=300 rejected=75 stale=10 callbacks=10");
    return 0;
}
