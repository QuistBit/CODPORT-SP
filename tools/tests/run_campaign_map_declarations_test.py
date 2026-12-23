"""Use the campaign Session, parser, linker, catalog decoder and map binding."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage

CHECK = r"""
#include "gsc_session.c"
#include <assert.h>

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int live,reads,releases,fault;
static char bytes[16],names[64][64];
static GscSession*owner;
static int cert(uint64_t n){return n==37&&live;}
static int acquire(void*ctx,const char*tree,GscSessionSource*out,char*error,size_t cap){
    assert(owner==ctx&&owner->busy&&reads<64);
    strcpy(names[reads++],tree);
    if(fault==1)return 0;
    if(fault>=12&&!strcmp(tree,"lost")){
        assert(!out->data&&!out->token&&!out->size);
        if(fault==23)live=0;
        if(fault==24)((char*)tree)[0]='x';
        if(fault==25){out->token=ctx;out->data=bytes;}
        return GSC_MAP_ATR_ABSENT;
    }
    strcpy(bytes,fault==2&&reads==2?"{":"leaf0\n");
    out->data=bytes;out->size=fault==3?131073:strlen(bytes);out->token=ctx;
    if(fault==4)live=0;
    if(fault==5)((char*)tree)[0]='x';
    if(fault==6)owner->view.session_id++;
    return fault==7?2:1;
}
static void release(void*ctx,const GscSessionSource*src){
    if(fault>=12&&!src->token){
        assert(ctx==owner&&!src->size&&!src->data);
        releases++;
        if(fault==26)live=0;
        return;
    }
    assert(owner==ctx&&src->token==owner&&src->data==bytes);
    memset(bytes,0,sizeof(bytes));releases++;
    if(fault==8)live=0;
    if(fault==9)owner->abort_requested=1;
}
static void compile_graph(GscSession*s,int trees){
    GscProgram*g=s->program=gsc_program_create_with_dynamic_randomfloat();
    GscDeveloperScriptSelection developer={0,{37,cert}};
    char why[1024]={0},code[12288]={0};
    assert(g&&gsc_program_select_anim_data(g)&&
           gsc_program_select_map_animation_namespace(g,&s->map_animation_names)&&
           gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&
           gsc_program_select_map_developer_script(g,&developer)&&
           gsc_program_select_r232_quoted_strings(g)&&gsc_program_select_local_identifier_case(g));
    assert(gsc_module_compile(g,"maps/caller",
           "#using_animtree(\"generic_human\");main(){shared\\utility::work();}"
           "// #using_animtree(\"ignore_comment\");\n"
           "unused(){return \"ignore_literal\";}",why,sizeof(why)));
    if(fault>=12){
        const char*use=fault==14?"hidden();":
            fault==15?"self thread HiDdEn();":fault==16?"return ::hidden;":
            fault==17?"if(0){hidden();}":fault==18?"return \"HIDDEN\";":
            fault==19?"thread hidden();":fault==20?"return shared\\utility::HiDdEn();":"";
        const char*body=fault==13?"return 9;":fault==21?"return #animtree;":
            "return %leaf0;";
        const char*name=fault==22?"main":fault==27?"init":fault==28?"precache":
            fault==29?"spawner":"hidden";
        snprintf(code,sizeof(code),
            "#using_animtree(\"LoSt\"); %s(){%s}"
            "#using_animtree(\"real\"); work(){%s return %%leaf0;}"
            "#using_animtree(\"LOST\"); spare(){return 1;}",name,body,use);
        assert(gsc_module_compile(g,"shared/utility",code,why,sizeof(why)));
        return;
    }
    size_t at=0;
    for(int i=1;i<trees;i++)
        at+=snprintf(code+at,sizeof(code)-at,"#using_animtree(\"RiG_%d\"); f%d(){return %%leaf0;}",i,i);
    if(fault==10)at+=snprintf(code+at,sizeof(code)-at,"#using_animtree(\"a/b\");");
    if(trees>1)at+=snprintf(code+at,sizeof(code)-at,"#using_animtree(\"rig_1\");");
    assert(at+32<sizeof(code));strcat(code,"work(){return %leaf0;}");
    assert(gsc_module_compile(g,"shared/utility",code,why,sizeof(why)));
}
static void trial(int mode,int count){
    GscSession*s=owner=calloc(1,sizeof(*owner));
    char why[1024]={0};
    GscSessionMapAnimationSelection selection={0};
    GscDeclarationNamespaceProvider provider={s,acquire,release,{37,cert}};
    GscMapAnimationNamespaceSelection resources={0};
    GscAnimationCatalog*base;
    assert(s);
    s->view.state=GSC_SESSION_EMPTY;s->view.session_id=11;
    s->modules_enabled=s->dynamic_randomfloat_enabled=s->host.enabled=s->root_map_enabled=1;
    s->root_map=selection.map_certificate=provider.certificate;live=1;
    selection.names.count=1;strcpy(selection.names.names[0],"generic_human");
    selection.catalogs[0].atr_bytes="leaf0\n";selection.catalogs[0].atr_size=6;
    assert(gsc_session_select_map_animation_namespace(s,&selection,why,sizeof(why)));
    base=s->animation_namespace_catalogs[0];assert(base);
    provider.certificate.receipt++;
    assert(!gsc_session_select_linked_map_declarations(s,&provider,why,sizeof(why)));
    provider.certificate.receipt--;
    assert(gsc_session_select_linked_map_declarations(s,&provider,why,sizeof(why)));
    assert(!gsc_session_select_linked_map_declarations(s,&provider,why,sizeof(why)));
    for(int round=0;round<(mode?1:2);round++){
        int trees=round?2:count;
        fault=mode;reads=releases=0;
        compile_graph(s,trees);
        s->busy=1;
        int ok=session_resolve_required_declarations(s,why,sizeof(why));
        assert(releases==reads-(fault==1)&&!s->runtime&&s->animation_namespace_catalogs[0]==base);
        if(mode>=12){
            if(mode==12||mode==13||mode==21){
                uint32_t handles[3]={0};const char*labels[3]={"work","hiDDen","spare"};
                assert(ok&&reads==2&&s->map_animation_names.count==2);
                assert(!strcmp(s->map_animation_names.names[1],"real"));
                resources.map_certificate=s->root_map;
                resources.catalogs[0]=base;resources.catalogs[1]=s->animation_namespace_catalogs[1];
                assert(resources.catalogs[1]&&!s->animation_namespace_catalogs[2]);
                assert(gsc_program_link_with_dynamic_randomfloat(s->program,"maps/caller",why,sizeof(why)));
                assert(gsc_program_link_function_count(s->program)==5);
                assert(gsc_program_bind_map(s->program,&resources,&s->boundMap));
                gsc_program_script_function_handles(s->program,"shared/utility",labels,handles,3);
                assert(handles[0]&&handles[2]&&!!handles[1]==(mode==13));
                assert(handles[1]==gsc_program_script_function_handle(s->program,"shared/utility","hiDDen"));
            }else{
                assert(!ok&&s->map_animation_names.count==1&&reads==(mode>=23&&mode<=26?1:2));
                if(mode<23||mode>26)assert(strstr(why,"missing ATR LoSt used by shared/utility::"));
                for(int i=1;i<GSC_MAP_ANIMATION_CATALOGS;i++)assert(!s->animation_namespace_catalogs[i]);
            }
        }else if(mode){
            assert(!ok&&s->map_animation_names.count==1);
            assert(reads==(mode>=10?0:mode==2?2:1));
            for(int i=1;i<GSC_MAP_ANIMATION_CATALOGS;i++)assert(!s->animation_namespace_catalogs[i]);
        }else{
            assert(ok&&reads==trees-1&&s->map_animation_names.count==trees);
            memset(&resources,0,sizeof(resources));resources.map_certificate=s->root_map;
            for(int i=0;i<trees;i++){
                resources.catalogs[i]=s->animation_namespace_catalogs[i];
                if(i){
                    char key[64];sprintf(key,"rig_%d",i);
                    assert(!strcmp(names[i-1],key)&&!strcmp(s->map_animation_names.names[i],key));
                }
            }
            assert(gsc_program_link_with_dynamic_randomfloat(s->program,"maps/caller",why,sizeof(why)));
            assert(gsc_program_bind_map(s->program,&resources,&s->boundMap));
        }
        live=1;s->abort_requested=0;
        assert(session_drop(s)&&s->map_animation_names.count==1&&s->animation_namespace_catalogs[0]==base);
        for(int i=1;i<GSC_MAP_ANIMATION_CATALOGS;i++)
            assert(!s->animation_namespace_catalogs[i]&&!s->map_animation_names.names[i][0]);
        s->busy=0;
    }
    session_animation_namespace_destroy(s);free(s);owner=NULL;
}
int main(void){
    trial(0,6);trial(0,44);trial(0,64);
    for(int i=1;i<=11;i++)trial(i,i==11?65:3);
    for(int i=12;i<=29;i++)trial(i,3);
    puts("PASS 6/44/64 trees, 3 reloads, 11 strict refusals, 18 absent ATR cases, real handle lookup and exact releases");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "trees.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "trees.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "trees.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
