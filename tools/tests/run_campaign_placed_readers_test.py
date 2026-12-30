"""Check the real VM witness and selected GAME readers with controlled provider failures."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage


CHECK = r"""
/* The actual two GAME admission functions are extracted below. The adjacent
 * ownership tables and Session are controlled peers in this VM fixture. */
enum {PC_OK,PC_COLD,PC_MIXED,PC_RETIRE,PC_MAP_WRITE,PC_SECOND_MAP_WRITE,PC_RESERVE,
      PC_TASK,PC_FRAME,PC_DIRECTORY,PC_BIRTH,PC_INSERTION,PC_OWNER,PC_QUERY,PC_BUSY,
      PC_REENTER,PC_RETURN,PC_BEFORE,PC_POST,PC_POST_BEFORE,PC_POST_REENTER,PC_EXTRA,
      PC_EXTRA_WRITE,PC_EXTRA_POINTER,PC_LIMIT};
static struct {
    GscRuntime *r;
    Task *q[4];
    PlacedCohortWitness *w;
    PlacedCohortPost *post;
    int mode,count;
    char trace[20];
} pc;
static struct {unsigned placedRows;}cod1ActorPrefix={3};
#ifndef MAX_GENTITIES
#define MAX_GENTITIES 1024
#endif
static unsigned cod1ScriptReservation[MAX_GENTITIES];
static void pc_note(char ch){
    CHECK(pc.r->entity_certificate_busy==1&&pc.count<18);
    pc.trace[pc.count++]=ch;
}
static int Cod1CohortHeader(uint64_t id){return id==73;}
static int Cod1CohortPlanCurrent(uint64_t id){
    if(id!=73||pc.mode==PC_COLD||pc.mode==PC_MAP_WRITE)return 0;
    pc_note('M');return 1;
}
static int Cod1ActorBspCohortCurrent(uint64_t id){
    CHECK(id==73);pc_note('F');
    if(pc.mode==PC_MAP_WRITE)pc.q[2]->event[0]^=1;
    return 1;
}
static int pc_other_map(uint64_t id){
    CHECK(id==77);pc_note('m');
    if(pc.mode==PC_RESERVE)cod1ScriptReservation[21]=7;
    if(pc.mode==PC_SECOND_MAP_WRITE)pc.q[2]->event[0]^=1;
    return 1;
}
static int pc_foreign(const GscEntityRef*q,uint64_t serial){
    CHECK(q->epoch==9&&q->generation==7);
    if(serial==104){
        pc_note('D');
        if(pc.mode==PC_EXTRA_WRITE)pc.q[2]->event[0]^=1;
        if(pc.mode==PC_EXTRA_POINTER)pc.post->candidate=(PlacedCohortWitness*)(uintptr_t)1;
        return 1;
    }
    CHECK(serial==102&&pc.w->checking);
    pc_note('B');
    switch(pc.mode){
    case PC_RESERVE:case PC_TASK:case PC_SECOND_MAP_WRITE:pc.q[2]->event[0]^=1;break;
    case PC_FRAME:pc.q[2]->frames[0].classic->locals[0].value.number=19.25f;break;
    case PC_DIRECTORY:pc.r->lifetime_tasks[1]=pc.q[0];break;
    case PC_BIRTH:pc.r->next_serial++;break;
    case PC_INSERTION:pc.r->r237_next_insertion++;break;
    case PC_OWNER:pc.q[2]->certificate.owner.generation++;break;
    case PC_QUERY:((GscEntityRef*)q)->generation++;break;
    case PC_BUSY:pc.r->entity_certificate_busy=0;break;
    case PC_REENTER:CHECK(!placed_cohort_liveness(pc.r,pc.w,1,0));break;
    case PC_RETURN:return 2;
    }
    return 1;
}
static int ActorInheritedCertificate(const GscEntityRef*q,uint64_t serial){
    CHECK(q->epoch==9&&q->slot>=20&&q->slot<=22&&q->generation==7&&serial==81+q->slot);
    if(cod1ScriptReservation[q->slot])return pc_foreign(q,serial);
    pc_note((char)('A'+q->slot-20));
    return !(pc.mode==PC_RETIRE&&serial==102);
}
@readers@
int pc_session_scope(const void*auth,GscRuntime*r,uint64_t id,uint32_t row,int kind){
    return auth==&pc&&r==pc.r&&id==1&&row==2&&kind==1;
}
static void pc_run(int mode){
    GscRuntime*r=calloc(1,sizeof(*r));
    GscMapExecutionCertificate map={73,Cod1ActorBspCohortCurrent};
    GscEntityExecutionCertificate cert={0};
    PlacedCohortPost post={0};
    PlacedCohortWitness prior={0};
    GscPlacedInitRun run={0};
    GscPlacedCohortPostHost host={0};
    int i,ok,extra=mode>=PC_EXTRA;
    const char*trace;
    CHECK(r);
    memset(&pc,0,sizeof(pc));pc.r=r;pc.mode=mode;pc.post=&post;
    memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));
    r->lifetime_enabled=1;r->next_serial=r->r237_next_insertion=1;
    for(i=0;i<4;i++){
        Task*t=pc.q[i]=task_acquire(r,1);CHECK(t);
        t->status=TASK_EVENT;t->serial=r->next_serial++;
        t->depth=1;t->frames[0].allocation=++t->frame_sequence;
        t->frames[0].classic=calloc(1,sizeof(*t->frames[0].classic));CHECK(t->frames[0].classic);
        t->map_certificate=map;
        t->certificate.owner=(GscEntityRef){9,20+i,7};
        t->certificate.serial=101+i;t->certificate.current=ActorInheritedCertificate;
        if(i==1&&(mode==PC_MIXED||mode==PC_SECOND_MAP_WRITE||mode==PC_RESERVE)){
            t->map_certificate.receipt=77;t->map_certificate.current=pc_other_map;
        }
        if(i==1&&(mode==PC_MIXED||mode==PC_SECOND_MAP_WRITE||(mode>=PC_TASK&&mode<=PC_RETURN)))
            t->certificate.current=pc_foreign;
        if(i==3){
            t->map_certificate=pc.q[1]->map_certificate;
            t->certificate=pc.q[1]->certificate;
        }
    }
    r->started=1;
    cert=pc.q[0]->certificate;
    if(extra){cert.current=pc_foreign;cert.serial=104;cert.owner.slot=23;}
    pc.w=placed_cohort_snapshot(r,1,2,&cert,&map);
    CHECK(pc.w&&pc.w->count==4&&pc.w->reader_count==3);
    r->placed_cohort=pc.w;pc.w->phase=PLACED_COHORT_BUSY;
    CHECK(!gsc_runtime_storage_separate(r,pc.w->readers,1));
    CHECK(!gsc_runtime_storage_separate(r,pc.w->readers+3,sizeof(*pc.w->readers)));
    if(mode==PC_BEFORE||mode==PC_POST_BEFORE)pc.q[3]->event[0]^=1;
    pc_scans=0;
    if(mode>=PC_POST){
        r->placed_cohort=&prior;prior.phase=PLACED_COHORT_BUSY;prior.pending=pc.w;
        pc.w->phase=PLACED_COHORT_POST;
        post.r=r;post.prior=&prior;post.candidate=pc.w;post.active=1;post.authority=&pc;
        post.run=&run;post.input=&host;post.certificate=cert;post.checking=mode==PC_POST_REENTER;
        memcpy(&post.seal,&run,sizeof(run));memcpy(&post.host,&host,sizeof(host));
        r->placed_cohort_post=&post;
        ok=placed_cohort_post_current(&post);
        r->placed_cohort_post=NULL;
    }else ok=placed_cohort_liveness(r,pc.w,1,0);
    trace=mode==PC_COLD?"FABC":mode==PC_MIXED?"MAmBC":mode==PC_MAP_WRITE?"F":
        mode==PC_SECOND_MAP_WRITE?"MAm":mode==PC_RESERVE?"MAmB":
        mode==PC_RETIRE||(mode>=PC_TASK&&mode<=PC_RETURN)?"MAB":
        mode==PC_BEFORE||mode==PC_POST_BEFORE||mode==PC_POST_REENTER?"":
        extra?"MABCD":"MABC";
    CHECK(!strcmp(pc.trace,trace));
    CHECK(!!ok==(mode==PC_OK||mode==PC_COLD||mode==PC_MIXED||mode==PC_POST||mode==PC_EXTRA));
    CHECK(!pc.w->checking&&!r->entity_certificate_busy);
    if(ok){
#if defined(COD1_VERIFY_COHORT) && COD1_VERIFY_COHORT
        CHECK(pc_scans==1+pc.count);
#else
        CHECK(pc_scans==1+(mode==PC_COLD||mode==PC_EXTRA)+2*(mode==PC_MIXED));
#endif
    }
    if(mode==PC_POST){
        pc.q[2]->event[0]^=1;
        CHECK(!placed_cohort_post_current(&post)&&!strcmp(pc.trace,"MABC"));
    }
    r->lifetime_tasks[1]=pc.q[1];r->placed_cohort=NULL;placed_cohort_free(r,pc.w);
    for(i=0;i<4;i++){task_results_clear(pc.q[i]);free(pc.q[i]);}
    free(r);
}
static void pc_all(void){
    int i;
    for(i=0;i<PC_LIMIT;i++)pc_run(i);
    printf("PASS %d placed authority transitions, exact order and mutation boundaries\n",PC_LIMIT);
}
"""


def reader(filename, name):
    text = (CAMPAIGN / "src/game/gsc_host" / filename).read_text(encoding="utf-8")
    start = text.index("int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    if args.verify:
        flags.append("/DCOD1_VERIFY_COHORT=1")
    checks = CHECK.replace("@readers@", "\n".join((
        reader("g_cod1_entity_host.c", "G_Cod1PlacedActorReader"),
        reader("g_cod1_actor_bootstrap_host.inc", "G_Cod1PlacedMapRead"),
    )))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        fixture = path / "src/game/cod1_gsc/gsc_vm_placed_cohort.inc"
        src = fixture.read_text(encoding="utf-8")
        begin = src.index("{", src.index("static int placed_cohort_same(")) + 1
        fixture.write_text(src[:begin] + "++pc_scans;" + src[begin:], encoding="utf-8")
        case = (ROOT / "tools/tests/gsc_vm_cohort_storage_test.c").read_text(encoding="utf-8")
        anchor = "int main(void){"
        assert case.count(anchor) == 1
        prefix = ("#define COD1_PLACED_NATIVE_READERS 1\n"
                  "#define gsc_session_placed_cohort_scope pc_session_scope\n"
                  "static unsigned pc_scans;\n")
        code = prefix + case.replace(anchor, checks + "\n" + anchor + "\n    pc_all();")
        (path / "placed_readers.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "placed_readers.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref",
                        "/stack:8388608", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "placed_readers.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
