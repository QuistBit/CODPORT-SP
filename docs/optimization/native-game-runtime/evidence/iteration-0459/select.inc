#include "../g_cod1_actor_thread_authority.h"
/* Every GAME profile selecting the R243 thread owner also selects the
 * typed link provider in the same idle Session, before program binding.
 * Either refusal makes the caller discard the entire unbound Session.
 * Selection does not certify a player, parent, tag or physical time. */
static int GscSelectThreadEntities(GscSession *session,char *error,size_t size){
    return gsc_session_select_r243_thread_entities(session,G_Cod1ScriptThreadAuthorityHost(),error,size) &&
           gsc_session_select_entity_links(session,G_Cod1EntityLinkHost(),error,size);
}
