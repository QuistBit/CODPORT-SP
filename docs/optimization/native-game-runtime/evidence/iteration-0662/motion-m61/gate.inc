/* Private GAME linkage. No transaction or result pointer enters VM. */
int M61Gate(void*ctx,const C141Seal*p,const M59Exchange*x){
    M58Txn*tx=(M58Txn*)ctx;
    int end;
    if(!M58Own(tx)||tx->m61Phase!=1||tx->m61Summary!=x||
       p!=x42.row+1||!x||!x->stable||x->blocks||x->chosen||!x->miss||
       memcmp(&tx->turn.id,&x->id,sizeof(x->id))||tx->turn.stamp!=x->stamp||
       memcmp(&tx->aim,&x->aim,sizeof(x->aim))){
        if(M58Own(tx))tx->m61Phase=-1;
        return 0;
    }
    tx->m61Phase=2;
    if(!M59Outer(tx,p)||tx->m61Phase!=2){tx->m61Phase=-1;return 0;}
#if defined(COD1_M59_X52) && COD1_M59_X52
    tx->m61Read=X52GameRead(p,M59Held,tx);
#endif
    end=M59Outer(tx,p);
    if(!end||tx->m61Phase!=2){tx->m61Phase=-1;return 0;}
    tx->m61Phase=3;
#if defined(COD1_M59_X52) && COD1_M59_X52
    return tx->m61Read==1?2:0;
#else
    return 1;
#endif
}
