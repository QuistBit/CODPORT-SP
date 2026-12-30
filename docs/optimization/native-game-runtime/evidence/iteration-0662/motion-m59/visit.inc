    if(start){
        M59Exchange x={0};
        int before=M59Outer(tx,p),sampled=0,read=0;
        if(before){
            x.id=tx->turn.id;x.stamp=tx->turn.stamp;x.aim=tx->aim;
        }
        rc=E0659Observe(p,before?&x:NULL);
        if(before&&rc==1&&x.stable==1&&M59Outer(tx,p)){
            sampled=1;
#if defined(COD1_M59_X52) && COD1_M59_X52
            if(!x.blocks&&!x.chosen)read=X52GameRead(p,M59Held,tx);
#endif
        }
        if(before){
            int end=M59Outer(tx,p);
            if(!end)tx->phase=M58_CANCELLED;
            G_Printf("[M59] h=%d f=%d slot=%u sample=%d end=%d blocks=%x expired=%x changed=%x fx=%x chosen=%llu x52=%d missing=%x grant=0\n",
                     p->now,p->gameFrame,p->ref.slot,sampled,end,x.blocks,x.expired,x.changed,x.effects,
                     (unsigned long long)x.chosen,read,0x7fu);
        }
    }
