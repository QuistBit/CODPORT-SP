# E0070 server-private interface patch

Parent `a470bcc8f6d363a28b1ed7c6b01de5f57449eb53`; candidate production tree `9de55ebd944ecd6087e931dac8e3ba4a5518515b`. [Standalone source patch](server-interface.patch). This is the Session/Program core stage; connecting a genuine GAME VFS producer is a separate integration patch.

The new GAME-private `gsc_session_select_required_declarations` accepts a zero-initialized provider descriptor containing read/release callbacks and a persistent metadata-owner certificate. Read receives a canonical tree name. It selects only the existing independent whole-retained-graph profile, before prepare; root-map, explicit namespace, turret, training-rig and function-admission compositions are refused. Original selectors retain their paths.

```mermaid
flowchart LR
  A[Select provider and certificate] --> B[Capture namespace mode before parsing]
  B --> C[Compile and link one Program]
  C --> D[Collect canonical retained declarations]
  D --> E[Read, copy, release and parse catalogs]
  E --> F[Publish metadata and owned catalogs]
  F --> G[Prepare Runtime and bind actual namespace]
```

The Program half records a pending state before parsing, preserving namespace-sensitive `owner_module`. After successful link it collects all retained `#using_animtree` declarations, including unused directives and dead branches, in declaration order. Exact duplicates collapse. Names must be decoded canonical ASCII `[a-z0-9_]`,1–63 bytes; one to eight distinct names are supported. Zero, invalid or ninth declarations fail before resource callbacks. This matches the supported whole-graph readiness policy; it does not substitute prelink admission bits, entry closure or a later Runtime mask.

Every nonzero read owns one captured release; only return1 is accepted. Read0 owns no lease. Source data is bounded, checked and copied before release. Parser inputs therefore survive release-time buffer mutation. Captured provider, Program, Session ID/state/logical time and certificate are checked across callbacks. Catalogs stage together; failure frees staging and never publishes a Runtime. The previous Runtime is retired before replacement acquisition; reload reacquires requirements for the new graph.

Program publication accepts only its exact staged name set and clears the pending Runtime guard. It publishes metadata, not resource/Actor authority. Session is the real consumer: actual production catalogs are parsed and committed before COMPILED/Runtime preparation. Later namespace binding still rejects missing leaves and stale owners. No MapReady/Actor cohort, playback, native query provider or fake native ID is installed.

The private header adds the provider type and core entry points. `GscProgram`/`GscSession` gain internal fields. Their layouts are opaque outside GAME; ENGINE syscalls, DLL entry exports, public value representation and client-facing structures are unchanged. GAME and the other modules compile from the candidate. Client/renderer/parallel worktree sources are untouched. Do not mix future interface extensions into client reconstruction without a separate reviewable patch.

Remaining integration must supply an actual GAME VFS provider under the existing genuine owner/epoch seal, validate legal profile composition and preserve file/memory lease cleanup on cancellation. The current GAME caller does not select this API, so the feature is not game-accepted or activated by a new Cvar. Actor/scoped admission is not widened by this patch. The existing capacity and unsupported profiles remain explicit limits, rather than silent fallbacks.
