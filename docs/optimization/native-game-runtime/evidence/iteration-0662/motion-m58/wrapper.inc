static void M49Think(gentity_t *ent,int terminal){
    M58Txn tx;
    if(m58Active){
        m58Nested=1;
        M58Body(ent,terminal,NULL);
        return;
    }
    if(!terminal||m47.phase!=2||m47.id.outer.slot!=m47.id.subject.slot){
        M58Body(ent,terminal,NULL);
        return;
    }
    memset(&tx,0,sizeof(tx));
    m58Nested=0;m58Active=(uintptr_t)&tx;
    M58Body(ent,terminal,&tx);
    m58Active=0;m58Nested=0;
}
