/* R133 and 34AE0 use the same single transition. Reject malformed or
 * substituted endpoints even when the new interval has the same width. */
static int randomint_request_valid(const GscRandomIntRequest*q) {
    if(!q||!q->operation_id||q->draw15!=UINT32_MAX)return 0;
    if(!q->low&&!q->high)return q->bound>0;
    return q->high>q->low&&(uint32_t)q->bound==(uint32_t)q->high-(uint32_t)q->low;
}
static int randomint_same_intent(const GscRandomIntRequest*a,const GscRandomIntRequest*b) {
    return a->operation_id==b->operation_id&&a->bound==b->bound&&a->low==b->low&&a->high==b->high;
}
static int randomint_reply_valid(const GscRandomIntRequest*before,const GscRandomIntRequest*after) {
    return randomint_request_valid(before)&&after&&randomint_same_intent(before,after)&&after->draw15<=32767u;
}
