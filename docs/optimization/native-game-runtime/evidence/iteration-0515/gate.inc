extern int GscMapPlayerSessionTake(const GscPlayerNativeRequest*,GscPlayerNativeResult*,int(*)(void*),void*,uint64_t,int);
typedef struct {int(*current)(void*);void*context;} PlayerEffectCall;
static int PlayerEffectCurrent(void*u){
 PlayerEffectCall*c=u;
 return cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&c->current(c->context)==1&&
    cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled;
}
