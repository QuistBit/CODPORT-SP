#ifndef GSC_DECLARATION_NAMESPACE_H
#define GSC_DECLARATION_NAMESPACE_H
#include "gsc_session.h"
/* GAME-private generic declaration metadata, selected once while EMPTY.
 * Uses the existing 1..8 copied catalog input and current map certificate.
 * It sets no root-map execution, arithmetic, Actor, playback or query grant.
 * Root-map selection is mutually exclusive in both orders; ordinary Actor
 * declarations retain their independent currentness/admission protocol.
 * Catalog bytes and the descriptor are borrowed only for this call. The
 * certificate's owner must outlive the Session. Unload preserves the copied
 * catalogs; reload creates a fresh Runtime namespace identity. */
int gsc_session_select_declaration_namespace(GscSession *,
    const GscSessionMapAnimationSelection *,char *,size_t);
#endif
