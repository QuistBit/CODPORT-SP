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
/* Additive automatic intake for the existing whole-retained-graph profile.
 * Canonical declarations are collected after link, without reparsing sources.
 * One to eight distinct declarations are required; function-admission/turret
 * profiles remain separate. This does not grant Actor or query authority.
 * read receives a canonical tree name, not a path. Every nonzero read result
 * owns exactly one release, even malformed/retired output; only result1 is
 * accepted. Buffers are copied before release. The provider/certificate owner
 * must outlive the Session. Reload reacquires catalogs for the new graph. */
typedef struct {
    void *user;
    GscSessionRead read;
    GscSessionRelease release;
    GscMapExecutionCertificate certificate;
} GscDeclarationNamespaceProvider;
int gsc_session_select_required_declarations(GscSession *,
    const GscDeclarationNamespaceProvider *,char *,size_t);
/* Private Program half, consumed by Session's synchronous prepare protocol.
 * Capture precedes parsing; collection/publication require successful link.
 * Pending capture cannot construct a Runtime. No catalogs or native IDs are
 * created by these metadata operations. */
int gsc_program_capture_required_declarations(GscProgram *);
int gsc_program_required_declarations(const GscProgram *,GscMapAnimationNames *);
int gsc_program_publish_required_declarations(GscProgram *,const GscMapAnimationNames *);
#endif
