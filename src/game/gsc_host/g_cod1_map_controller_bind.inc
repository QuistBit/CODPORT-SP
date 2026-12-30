#include "../g_cod1_actor_scripted_controller.h"
static int GscMapControllerBind(GscSession*s,char*error,size_t cap){
 return gsc_session_select_r243_controller_with_cleanup(s,G_Cod1ActorScriptedControllerHost(),
        G_Cod1ActorSelectWithCleanup,error,cap);
}
