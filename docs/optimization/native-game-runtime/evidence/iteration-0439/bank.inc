void newBank(int phase){
    static const cod1DObjInstance_t *client;
    cdTreeSlot_t *s=cdTrees+144;
    if(!phase){
        assert(s->pose&&s->pose->bank.count==1&&s->pose->bank.bones==10);
        client=s->client.model;assert(client&&client==s->server.model);
    }else{
        assert(client==s->client.model&&client!=s->server.model);
        if(phase==1||phase==3||phase==5)assert(!s->pose);
        if(phase==2||phase==4){
            assert(s->pose&&s->pose->bank.count==1);
            assert(s->pose->bank.bones==(phase==2?10:48));
            assert(s->pose->bank.map[0][1]==(phase==2?127:2));
        }
        if(phase==6)assert(s->pose&&s->pose->bank.count==1&&s->pose->bank.bones==32&&s->pose->bank.map[0][1]==30);
        if(phase==5)assert(!s->server.model&&s->owner&&s->owner->playback);
    }
}
