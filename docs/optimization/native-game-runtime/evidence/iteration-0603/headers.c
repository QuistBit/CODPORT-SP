/* Compile the two formerly unreferenced private headers at their real x86
 * boundary. Compare the state-11 adapter against the previous definition
 * and make the constructor field reader observe every argument. */
#define G_Cod1ActorConstructorFieldHost TestConstructorFields
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_animation.h"
#include "g_cod1_actor_traverse_core.h"
#include "old_traverse.inc"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int caller,visits,accept;
static GscEntityRef from,to;
static char name[]="neighbor",error[27];
static int readRef(void*user,const GscEntityRef*ref,const char*field,GscEntityRef*out,char*report,size_t size){
    assert(user==&caller&&ref==&from&&field==name&&out==&to&&report==error&&size==sizeof(error));
    visits++;
    if(accept)*out=*ref;
    return accept;
}
const GscEntityFieldHost *TestConstructorFields(void){
    static GscEntityFieldHost host;
    host.user=&caller;host.read_reference=readRef;return &host;
}
int main(void){
    int top,levels,seq,st,k,count,mode,combos=0,rc,rc2;
    const GscEntityFieldHost*fields=G_Cod1ActorAnimationFieldHost();
    cod1ActorCriticalState_t a,b;
    _set_error_mode(_OUT_TO_STDERR);
    assert(fields&&fields->read_reference&&fields->read&&fields->write&&fields->classify);
    from.epoch=42;from.slot=9;from.generation=11;
    for(accept=0;accept!=2;++accept){
        assert(fields->read_reference(fields->user,&from,name,&to,error,sizeof(error))==accept);
        assert(visits==accept+1);
        assert(accept?!memcmp(&from,&to,sizeof(from)):!to.epoch&&!to.generation&&!to.slot);
    }
    assert(C1TraversePush(NULL)==OldTraversePush(NULL));
    for(top=-2;top<=6;top++){
        levels=top<1||top>5?1:top==1?12:top==2?144:1728;
        for(seq=0;seq<levels;seq++)for(mode=0;mode<2;mode++)for(count=-1;count<15;count++){
            memset(&a,0,sizeof(a));a.top=top;a.command_count=count;a.native_cell02a4=mode;
            for(k=0;k<13;k++){a.commands[k].operation=(seq+k)%4;a.commands[k].state=7+k%5;}
            for(k=1,st=seq;k<=top&&k<6;k++){
                if(k<=3){a.stack[k]=st%12;st/=12;}
                else a.stack[k]=(seq+7*k)%12;
            }
            b=a;rc=OldTraversePush(&a);rc2=C1TraversePush(&b);
            assert(rc==rc2&&!memcmp(&a,&b,sizeof(a)));combos++;
        }
    }
    printf("headers traverse=%d reference=%d PASS\n",combos,visits);
    return 0;
}
