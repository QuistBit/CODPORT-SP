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
/* The same intake may instead serve a previously selected map root.
 * The provider must match that exact execution certificate. No independent
 * metadata profile is promoted, and no execution host is implicit. */
int gsc_session_select_required_map_declarations(GscSession *,
    const GscDeclarationNamespaceProvider *,char *,size_t);
/* Private Program half, consumed by Session's synchronous prepare protocol.
 * Capture precedes parsing; collection/publication require successful link.
 * Pending capture cannot construct a Runtime. No catalogs or native IDs are
 * created by these metadata operations. */
int gsc_program_capture_required_declarations(GscProgram *);
int gsc_program_required_declarations(const GscProgram *,GscMapAnimationNames *);
int gsc_program_publish_required_declarations(GscProgram *,const GscMapAnimationNames *);
/* Ordinary map profile. Keep the existing generic_human Actor catalog
 * first. Read the other declarations from this compiled module graph
 * before linking. No Runtime or playback authority is granted here. */
int gsc_session_select_linked_map_declarations(GscSession *,
    const GscDeclarationNamespaceProvider *,char *,size_t);
/* Only the linked-map reader may report an absent VFS entry with this
 * status and an entirely empty source. It still receives one release.
 * Ordinary read failures and invalid/empty bytes are never optional. */
#define GSC_MAP_ATR_ABSENT (-0x415452)
int gsc_program_publish_map_catalogs(GscProgram *,const GscMapAnimationNames *,
    const GscMapAnimationNames *,char *,size_t);
int gsc_program_linked_map_declarations(const GscProgram *,GscMapAnimationNames *);
int gsc_program_publish_linked_map_declarations(GscProgram *,const GscMapAnimationNames *);
/* Independent read-only XAnim duration capability. Explicit FP controls do
 * not select scalar arithmetic, Actor/turret playback or native root state.
 * Selection and host are copied; query current/context stay borrowed. */
typedef struct {
    GscAnimationLengthHost host;
    GscModuleFloatArithmeticProfile profile;
} GscDeclarationAnimationLengthSelection;
int gsc_session_select_declaration_animation_length(GscSession *,
    const GscDeclarationAnimationLengthSelection *,char *,size_t);
int gsc_program_select_declaration_animation_length(GscProgram *,
    const GscModuleFloatArithmeticProfile *);
int gsc_runtime_select_declaration_animation_length(GscRuntime *,
    const GscDeclarationAnimationLengthSelection *);
/* Existing loaded-weapon metadata under the independent declaration owner.
 * Does not enable Actor/turret or root-map execution. */
int gsc_session_select_declaration_weapon_model(GscSession *,
    const GscWeaponModelHost *,char *,size_t);
/* Early call admission is metadata only. The copied field provider and real
 * EntityHost must refuse world operations until their same-map services are
 * ready. No Actor/root-map/Training grant. Only qualified ammo constructors
 * and literal flags0/1 are added; legacy item profiles remain exclusive. */
int gsc_program_select_declaration_items(GscProgram *);
int gsc_session_select_declaration_items(GscSession *,
    const GscEntityFieldHost *,char *,size_t);
/* Independent declared-leaf StartOrigin/StartAngles metadata, at normalized
 * phase0 with the existing explicit PC53/nearest kernel. Catalogs may still
 * be pending automatic postlink intake. No Actor/root-map execution grant. */
int gsc_program_select_declaration_start_pose(GscProgram *);
int gsc_session_select_declaration_start_pose(GscSession *,
    const GscStartOriginHost *,char *,size_t);
#endif
