"""Build the active GAME source with read-only observation of the Training gate."""
from pathlib import Path
import runpy
import sys
import types

ROOT = Path.cwd()
BASE = ROOT / "docs/optimization/native-game-runtime/evidence"
updates = {}


def replace(name, before, after):
    path = "src/game/" + name
    data = updates.get(path)
    if data is None:
        data = (ROOT / path).read_text(encoding="utf-8")
    assert data.count(before) == 1, (name, data.count(before), before)
    updates[path] = data.replace(before, after)


replace("gsc_host/g_cod1_entity_host.c",
    "    if ( !EntityTriggerOriginEligible( ent ) ) {",
    '''    if (ent->targetname && !strcmp(ent->targetname, "start_gate") && origin)
        G_Printf("[E0330 GATE_ORIGIN] slot=%u tick=%d eligible=%d old=%.1f,%.1f,%.1f request=%.1f,%.1f,%.1f\\n",
            ref->slot, level.time, EntityTriggerOriginEligible(ent), ent->r.currentOrigin[0], ent->r.currentOrigin[1], ent->r.currentOrigin[2], origin[0], origin[1], origin[2]);
    if ( !EntityTriggerOriginEligible( ent ) ) {''')
replace("gsc_host/g_cod1_entity_host.c",
    '''    if ( !EntityTriggerOriginEligible( &g_entities[ref->slot] ) ) {
        EntityError( error, size, "trigger changed eligibility during position update" );
        return 0;
    }
    return 1;''',
    '''    if ( !EntityTriggerOriginEligible( &g_entities[ref->slot] ) ) {
        EntityError( error, size, "trigger changed eligibility during position update" );
        return 0;
    }
    if (ent->targetname && !strcmp(ent->targetname, "start_gate"))
        G_Printf("[E0330 GATE_LINK] slot=%u tick=%d at=%.1f,%.1f,%.1f mins=%.1f,%.1f,%.1f maxs=%.1f,%.1f,%.1f\\n",
            ref->slot, level.time, ent->r.currentOrigin[0], ent->r.currentOrigin[1], ent->r.currentOrigin[2],
            ent->r.absmin[0], ent->r.absmin[1], ent->r.absmin[2], ent->r.absmax[0], ent->r.absmax[1], ent->r.absmax[2]);
    return 1;''')
replace("g_active.c",
    '''			if ( !trap_EntityContactCapsule( mins, maxs, hit ) ) {
				continue;
			}''',
    '''            const qboolean contact = trap_EntityContactCapsule(mins, maxs, hit);
            if (ent->s.number == 0 && hit->targetname && !strcmp(hit->targetname, "start_gate")) {
                static int printedAt = -1000;
                static int previous = -1;
                if (contact != previous || level.time - printedAt >= 500) {
                    G_Printf("[E0330 GATE_CONTACT] slot=%d tick=%d player=%.1f,%.1f,%.1f contact=%d\\n",
                        hit->s.number, level.time, ent->client->ps.origin[0], ent->client->ps.origin[1], ent->client->ps.origin[2], contact);
                    printedAt = level.time;
                    previous = contact;
                }
            }
			if ( !contact ) {
				continue;
			}''')
replace("g_trigger.c",
    "	G_Cod1GscTestEntityTouchEvent( self, other );",
    '''    if (self->targetname && !strcmp(self->targetname, "start_gate")) {
        const int admitted = G_Cod1GscTestEntityTouchEvent(self, other);
        static int printedAt = -1000;
        if (level.time - printedAt >= 500) {
            G_Printf("[E0330 GATE_TOUCH] slot=%u tick=%d admission=%d\\n", selfRef.slot, level.time, admitted);
            printedAt = level.time;
        }
    } else {
	    G_Cod1GscTestEntityTouchEvent( self, other );
    }''')
replace("cod1_gsc/gsc_vm_event_payloads.inc",
    '''    if(descriptor==ENTITY_EVENT_WAITTILL)
        return payload_register(r,task,frame,owner,event,args,argc,line,object);
    if(descriptor!=ENTITY_EVENT_NOTIFY)return rfail(r,line,"invalid payload event descriptor");
    return payload_deliver_owner(r,owner,event,values+1,argc-1,line,NULL,object)>=0;''',
    '''    if(descriptor==ENTITY_EVENT_WAITTILL) {
        const int result = payload_register(r,task,frame,owner,event,args,argc,line,object);
        const Func *root = r->program->funcs + task->frames[0].fn;
        if (!strcmp(r->program->modules[root->module], "maps/training") && !strcmp(root->name, "go_gate")) {
            fprintf(stderr, "[E0330 GATE_WAIT] task=%llu logical=%d line=%d owner=%d event=%s admitted=%d\\n",
                (unsigned long long)task->serial, r->now_ms, line, owner ? (int)owner->slot : -1, event, result);
            fflush(stderr);
        }
        return result;
    }
    if(descriptor!=ENTITY_EVENT_NOTIFY)return rfail(r,line,"invalid payload event descriptor");
    {
        const int matched = payload_deliver_owner(r,owner,event,values+1,argc-1,line,NULL,object);
        if (!strcmp(event, "objective2_complete")) {
            fprintf(stderr, "[E0330 GATE_LEVEL] logical=%d line=%d woke=%d\\n", r->now_ms, line, matched);
            fflush(stderr);
        }
        return matched >= 0;
    }''')
sys.modules["proposal_sources"] = types.SimpleNamespace(ROOT=ROOT, all_sources=lambda: updates)
runpy.run_path(str(BASE / "iteration-0308/build_candidate.py"), run_name="__main__")
