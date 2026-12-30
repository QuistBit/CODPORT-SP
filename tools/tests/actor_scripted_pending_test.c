/* Replay an unconsumed Actor push through the real prospective queue reducer. */
#include <stdio.h>
#include <string.h>
#include "g_cod1_actor_scripted_prefix.h"
#include "g_cod1_actor_scripted_queue_core.h"
#include "pending.inc"

#define CHECK(x) do { if(!(x)){fprintf(stderr,"%s:%d %s\n",__FILE__,__LINE__,#x);return 1;} } while(0)
#define REFUSE(field,value) do { \
    cod1ActorRecord_t bad=actor; bad.field=(value); \
    CHECK(!FreshPrefixReady(&bad)); ++rejected; \
} while(0)

int main(void){
    int alive, round, rejected=0, repeated=0;
    for(alive=0;alive<=1;++alive){
        cod1ActorRecord_t actor={0}, before;
        cod1ActorCriticalState_t state, expected;
        actor.serial=actor.turretMount.serial=actor.scriptedAux.actorSerial=3;
        actor.scriptedAux.revision=1;
        actor.scriptedAux.record=FRESH_AUX_EMPTY;
        actor.scriptedAux.link=FRESH_LINK_UNATTACHED;
        actor.turretMount.initialized=1;
        actor.critical.stack[0]=actor.turretMount.currentStack[0]=4;
        actor.defaults.lifeWords[(0x2a4-0x26c)/4]=alive;
        CHECK(FreshPrefixReady(&actor));
        state=ActorStateQueueKernel(&actor);
        CHECK(Cod1ActorScriptedQueuePush(&state)==1);
        ActorStateQueueCommit(&actor,&state);
        actor.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
        actor.scriptedAux.admitted=1;
        ++actor.scriptedAux.revision;
        for(round=0;round<32;++round){
            before=actor;
            CHECK(FreshPrefixReady(&actor));
            CHECK(!memcmp(&actor,&before,sizeof(actor)));
            state=ActorStateQueueKernel(&actor);
            expected=state;
            CHECK(Cod1ActorScriptedQueuePop(&expected)==1);
            CHECK(Cod1ActorScriptedQueuePush(&expected)==1);
            CHECK(Cod1ActorScriptedQueuePush(&state)==1);
            CHECK(!memcmp(&state,&expected,sizeof(state)));
            CHECK(state.command_count==1&&state.top==1&&state.stack[0]==4&&state.stack[1]==9);
            CHECK(state.commands[0].operation==2&&state.commands[0].state==9);
            ActorStateQueueCommit(&actor,&state);
            CHECK(!memcmp(&actor.turretMount,&before.turretMount,sizeof(actor.turretMount)));
            ++actor.scriptedAux.revision;
            ++repeated;
        }
        REFUSE(scriptedAux.prefix,FRESH_PREFIX_INVALID);
        REFUSE(scriptedAux.admitted,0);
        REFUSE(scriptedAux.admitted,2);
        REFUSE(scriptedAux.record,FRESH_AUX_OWNED);
        REFUSE(scriptedAux.record,FRESH_AUX_UNKNOWN);
        REFUSE(scriptedAux.link,FRESH_LINK_ATTACHED);
        REFUSE(scriptedAux.link,FRESH_LINK_UNKNOWN);
        REFUSE(turretMount.initialized,0);
        REFUSE(turretMount.serial,4);
        REFUSE(turretMount.mounted,1);
        REFUSE(turretMount.currentTop,1);
        REFUSE(turretMount.currentStack[0],3);
        REFUSE(critical.command_count,0);
        REFUSE(critical.command_count,2);
        REFUSE(critical.commands[0].operation,1);
        REFUSE(critical.commands[0].operation,3);
        REFUSE(critical.commands[0].state,8);
        REFUSE(critical.top,0);
        REFUSE(critical.top,2);
        REFUSE(critical.stack[0],3);
        REFUSE(critical.stack[1],8);
        /* When the first push has already been consumed a new request is
         * a replace (1,9), not the still pending (2,9) case under test. */
        if(alive){
            state.command_count=0;
            CHECK(Cod1ActorScriptedQueuePush(&state)==1);
            CHECK(state.command_count==1&&state.commands[0].operation==1&&state.commands[0].state==9);
            ActorStateQueueCommit(&actor,&state);
            CHECK(!FreshPrefixReady(&actor));
        }
    }
    printf("ACTOR_PENDING repeated=%d rejected=%d consumed_replace=1\n",repeated,rejected);
    return 0;
}
