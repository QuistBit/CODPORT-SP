#ifndef BG_COD1_BULLET_PRIORITY14_H
#define BG_COD1_BULLET_PRIORITY14_H

/* GAME 48BD0 uses one set of hit priorities for a given bullet type,
 * whether the shot originated from player input or an animation script. */
static void C1B14TraceRequest(cod1LocationTraceRequest_t *q,int owner,int rifle,
                              const float start[3],const float end[3]){
    static const unsigned char priority[2][COD1_LOCATION_PRIORITIES]={
        {1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0},
        {1,9,9,9,8,7,6,6,6,6,5,5,4,4,4,4,3,3,0,0}};
    memset(q,0,sizeof(*q));
    q->version=COD1_LOCATION_TRACE_VERSION;q->bytes=sizeof(*q);
    q->mask=UINT32_C(0x0280e031);q->owner=owner;q->suppressedEntity=ENTITYNUM_NONE;
    memcpy(q->priorities,priority[rifle!=0],sizeof(q->priorities));
    memcpy(q->start,start,sizeof(q->start));memcpy(q->end,end,sizeof(q->end));
}
#endif
