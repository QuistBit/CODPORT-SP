#include "binding_prior.inc"
static int choiceChecks,choiceFault;static SNABinding*choiceInput;
static int choice_current(void*u){(void)u;++choiceChecks;
 if(choiceFault==1&&choiceChecks==1)return 0;
 if(choiceFault==2&&choiceChecks==2)return 0;
 if(choiceFault==3&&choiceChecks==2)S_Cod1NativeAliasClear();
 if(choiceFault==4&&choiceChecks==2)S_Cod1LoadedInvalidate(s_knownSfx+snaRows[1]->handles[0]);
 if(choiceFault==5&&choiceChecks==1)choiceInput->generation++;
 if(choiceFault==6&&choiceChecks==2)choiceInput->generation++;
 return 1;
}
static void choice_world(SNABinding*b){bind_setup();table="name,sequence,file,channel,loop,type,probability\nloop,30,a.wav,weapon,looping,loaded,0\nloop,1,b.wav,weapon,looping,loaded,1\nloop,20,c.wav,weapon,looping,loaded,0\n";assert(bind_read(1));memset(b,0,sizeof(*b));b->scope=snaRows[1]->scope;b->generation=snaRows[1]->generation;choiceChecks=choiceFault=0;choiceInput=b;}
int main(void){SNABinding b;SNAChoice c,old,poison;unsigned k;uint64_t serial;int groups=0,n;
 assert(!BindingMain());memset(&poison,0xa5,sizeof(poison));
 choice_world(&b);assert(snaRows[1]->order[0]==1&&snaRows[1]->order[1]==2&&snaRows[1]->order[2]==0&&!snaRows[1]->choice_serial&&!snaRows[1]->marks[0]);assert(S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL)&&c.variant==1&&c.serial==1&&draws==2&&snaRows[1]->marks[0]==1&&S_Cod1NativeAliasChoiceCurrent(&c));++groups;
 n=reads;assert(CG_Cod1NativeSoundRegister(1)&&reads==n&&snaRows[1]->choice_serial==1&&snaRows[1]->marks[0]==1&&S_Cod1NativeAliasChoiceCurrent(&c));++groups;
 old=c;assert(S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL)&&c.serial==2&&c.variant==1&&!S_Cod1NativeAliasChoiceCurrent(&old)&&S_Cod1NativeAliasChoiceCurrent(&c));++groups;
 old=c;old.variant=0;assert(!S_Cod1NativeAliasChoiceCurrent(&old));++groups;
 for(k=1;k<=6;k++){choice_world(&b);choiceFault=k;c=poison;assert(!S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL)&&!memcmp(&c,&poison,sizeof(c)));if(k==1||k==5)assert(!draws&&!snaRows[1]->choice_serial);else assert(draws==2);if(k==2||k==6)assert(snaRows[1]->choice_serial==1&&snaRows[1]->marks[0]==1);++groups;}
 choice_world(&b);snaRows[1]->choice_serial=UINT64_MAX;c=poison;assert(!S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL)&&!draws&&!memcmp(&c,&poison,sizeof(c)));++groups;
 choice_world(&b);b.generation++;c=poison;assert(!S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL)&&!draws&&!memcmp(&c,&poison,sizeof(c)));++groups;
 choice_world(&b);assert(S_Cod1NativeAliasChoose(&b,&c,choice_current,NULL));serial=c.binding.generation;S_Cod1NativeAliasClear();assert(!S_Cod1NativeAliasChoiceCurrent(&c)&&CG_Cod1NativeSoundRegister(1)&&snaRows[1]->generation!=serial&&!snaRows[1]->choice_serial&&!snaRows[1]->marks[0]);++groups;
 S_Cod1NativeAliasClear();assert(!bindingAllocations);printf("PASS %d registered alias choice groups\n",groups);assert(groups==13);return 0;
}
