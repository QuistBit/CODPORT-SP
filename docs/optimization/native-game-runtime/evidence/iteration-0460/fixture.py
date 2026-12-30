from pathlib import Path
w=Path('build/native-game-runtime/iteration-0460')
prev=w.parent/'iteration-0459/joint'
src=w/'candidate-src/src'
def put(name,s):
    data=(s.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
def part(name,start,end):
    t=(src/name).read_text(encoding="utf-8-sig")
    i=t.index(start)
    return t[i:t.index(end,i)]
s=(prev/'session_fixture.inc').read_text(encoding="utf-8-sig")
a=s.index(' *found=');b=s.index('\n}',a)
s=s[:a]+''' *found=!strcmp(k,"targetname")&&(!strcmp(n,"actor")||!strcmp(n,"trigger"));
 if(*found)*r=!strcmp(n,"actor")?kid:tailRef;
 return 1;'''+s[b:]
put('session_fixture.inc',s)
put('trigger.inc',part('game/g_trigger.c','int G_Cod1TriggerUseEligible( const gentity_t *ent ) {','/* R87 bounded USE'))
obj=part('cgame/cg_cod1_objectives.h','static const char *CG_Cod1LocalizeComposed','const char *CG_Cod1MessageLocalize')
obj+=part('cgame/cg_cod1_objectives.h','const char *CG_Cod1MessageLocalize','\n}')+'\n}\n'
obj+=part('cgame/cg_cod1_prompts.h','static void CG_Cod1CustomHintExpand','static void CG_Cod1DrawUsePrompt')
obj+='static const char *display(int index){static char line[1024];line[0]=0;\n'
obj+=part('cgame/cg_cod1_prompts.h','        if(cgs.cod1MapEntities&&index>0&&index<MAX_COD1_SCRIPT_HINTS)','        if (cgs.cod1MapEntities && index==COD1_HINT_USE_VALUE)')
put('display.inc',obj+'return line;\n}')
