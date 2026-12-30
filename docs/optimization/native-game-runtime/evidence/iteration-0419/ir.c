/* Inspect parser edges only. No replacement source, graph execution or patched VM. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...){(void)fmt;}
#define ASSERT(v) do{if(!(v)){fprintf(stderr,"%d %s %s\n",__LINE__,#v,why);exit(1);}}while(0)
static int mapCurrent(uint64_t a){return a==99;}
static char buffer[64000],why[512];
static void inspect(int enabled){
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscMapAnimationNames names={0};GscDeveloperScriptSelection dev={enabled,{99,mapCurrent}};
 names.count=1;strcpy(names.names[0],"generic_human");
 ASSERT(g&&gsc_program_select_anim_data(g)&&gsc_program_select_map_animation_namespace(g,&names));
 ASSERT(gsc_program_select_map_developer_script(g,&dev));
 ASSERT(gsc_module_compile(g,"animscripts/setposemovement",buffer,why,sizeof(why)));
 int i,branch=-1;
 for(i=0;i<g->code_count;i++){
  const Instr*ins=g->code+i;
  if(ins->line>=1087&&ins->line<=1091){
   printf("dev=%d pc=%d line=%d kind=%d dest=%d skip=%d\n",enabled,i,ins->line,ins->kind,ins->dest,developer_skip_region(g,i));
   if(ins->kind==I_JZ&&ins->line==1087)branch=i;
  }
 }
 ASSERT(branch>=0&&branch+4<g->code_count);
 Instr*v=g->code+branch;
 ASSERT(v[1].kind==I_CALL&&v[1].line==1088&&v[2].kind==I_JUMP&&v[2].line==1089);
 ASSERT(v[0].dest==branch+3&&v[3].line==1090&&v[2].dest==branch+4);
 ASSERT(v[4].kind==I_CALL&&v[4].line==1091&&v[1].argc==5&&v[4].argc==5);
 ASSERT(!_stricmp(v[1].name,"PlayTransitionAnimation")&&!_stricmp(v[4].name,v[1].name));
 ASSERT(developer_skip_region(g,branch+3)==branch+(enabled?3:4));
 ASSERT(developer_skip_region(g,branch+4)==branch+4);
 gsc_program_free(g);
}
int main(void){
 FILE*f=fopen("pose.txt","rb");ASSERT(f&&fread(buffer,1,sizeof(buffer),f)==41454&&feof(f));fclose(f);
 inspect(0);inspect(1);return 0;
}
