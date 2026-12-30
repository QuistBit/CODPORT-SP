# E0221 / iteration0219 — native localized PK3 ownership

Parent `377df9a97146176dd6d0cf2a56cbcf83100b90af`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` unchanged. New review candidate full `fc86e0b8838132322fc13e863c1ddfc3e612c062` / src `090d6b5fc46399eb9d74b76d634594e9337e5ddf`,11files, not activated. Two-file increment: files.c and private cod1_fs_localized_owner.inc. [Separate increment and complete patches](proposal-inputs.json) replay to the exact candidate source tree; no server-owner/OFF-sound/client merge.

Implemented native localized PK3 metadata, insertion, language token/sort and eligibility in the isolated configuration review. Early cl_language and the original fs_ignoreLozalized owners feed four real lookup/list consumers. The authored foreign-language counterexample now selects English or French correctly, and ignore filters localized resources. Localized game_language directory creation and full startup remain pending.

## Connected production change

Private searchpath gains localized/language, restoring20bytes on x86; no public DLL/header/syscall ABI changes. Actual PK3 loader classifies localized_ names, extracts an alphabetic language token after10bytes with the native index63 bound, resolves14original language identifiers and skips unknown localized packages with a warning. A cast to unsigned char at the CRT alpha boundary avoids invalid signed-byte input; original-resource identifiers and captured comparison cases match. Warning presentation remains bounded/local and does not reproduce the original one-time supported-language list.

Sorting uses the original temporary10-space localized prefix and English-first comparison when both operands are localized, followed by the actual path comparator. Existing sp_/mp_ handling is retained. Nonlocalized nodes push the head; localized nodes insert after the existing leading nonlocalized run, preserving native single-head behavior. Directory nodes in this part remain nonlocalized; actual native game_language directory construction is the next separate part, not a guessed inherited flag.

FS startup now obtains cl_language0/ARCHIVE|LATCH and exact misspelled fs_ignoreLozalized0/LATCH|CHEAT, with CLI cl_language handled before startup. These names have real metadata/query consumers; no dormant provider or guessed loc_language was introduced. The later client lookup resolves the same Cvar by name, but complete language availability/fallback/restart/UI behavior remains unaccepted.

One eligibility owner is called before lookup in both FS_FOpenFileRead loops (exists/open), FS_FileIsInPAK and FS_ListFilteredFiles. Nonlocalized paths always pass. Localized paths require ignore integer0 and node.language equal current language. Pure/package protection, file handles, allocation ownership, archive clear/Cvar pending-value behavior and config filename pairing remain intact. Reference/export/checksum policy outside these four loops is explicitly still pending.

## Evidence and regression

Six complete original functions execute against the changed actual production helpers: insert4248b0, eligible421910, token424700, sort4247a0, pathcmp424420, compare4406f0.62comparisons per configuration:10insertions,8eligibility states,8tokens and36sort pairs. All47conditional instructions and nonoperand bytes are unchanged;17absolute operands/7direct calls relocate only declared image owners/functions and the CRT isalpha leaf. [Bindings](NATIVE_BINDINGS.json), [audit](CONTROL_FLOW_AUDIT.json), [plain](owners-plain-receipt.json), [ASan](owners-asan-receipt.json). Native instruction bytes stay private and are not sanitizer-instrumented. An initial fixture comparison of unused token-buffer tail bytes was corrected to compare C strings; production code was unchanged.

15actual VFS groups/plain+ASan execute complete files.c/ZIP/OS disk/Cvar/command owners. The unchanged E0220 control already demonstrates foreign French selection. New candidate selects English0, then forced French1; the foreign-only entry is absent from exists/PAK/list queries, and ignore denies localized reads. Original default/configure resources still match all3private hashes. Missing/native-empty/native-nonempty config authority, preserved read-only legacy, real serialization/reload and home/main/mod writes pass. This remains a host-initialized mount context, not execution of whole FS_Startup/Com_Init or full native mount equivalence. [Plain](vfs-plain-receipt.json), [ASan](vfs-asan-receipt.json).

ASan covers full files.c/private owner/OS-list/log host and Cvar/md4/unzip TUs; unchanged Cmd/q_shared objects and original instructions are not instrumented. Owned children are bounded/reaped; no compiler warnings. Original commercial assets and native code are not modified/distributed. Components are sufficient for this mechanism; the game was not launched. No speed claim.

ENGINE rebuilt one files.c TU with the new include and linked61qualified objects; three DLLs reused. Actual sourceDependencies/raw source/header/object/binary hashes are recorded. An initial copied-log name collision prevented linking that attempt; final engine-v2 uses unique labels and fresh source/dependency validation. [Build/commands/process CPU/wall/memory/limits](validation-summary.json). User E0185 GAME/ZIP and frozen sound/server owner remain unchanged.

## Remaining acceptance

This closes P9M2A5E1 (PK3 metadata/filtering), not all P9M2A5E. Native game_language directory existence/duplicate/write-game construction, complete language bootstrap/availability/fallback/restart, localized reference/export/pure/checksum policy, detailed diagnostics and full Windows/early language/dialogs/graphics/startup/game acceptance remain pending. The proposal stays unactivated. Earlier unchanged Cvar/recommendation proofs are reused; full-startup archive counts with the new language registration are not inferred from the old host context.

Reproduce in configured x86 MSVC developer environment using exact candidate and qualified objects from the manifest:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0219/run_vfs.py --root . --steam <local-original-install> --resources <private-E0219-inputs> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0219/run_owners.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
```

Add --asan. Next: P9M2A5E2 implement native game_language directory constructors in exact iteration0219/proposal. Use saved424e10..4250db,4250e0 wrapper and early425950 callers: existence/duplicate/localized-language checks, write game changed only by nonlocalized owner, base/home/mod order and all14language mounts. Keep PK3 classification independent according to original4248f0, do not guess parent-flag inheritance. Reuse E0221 PK3/helper/build references; compare the changed constructor with native under bounded path/allocation/list leaves, run the real VFS regression for new directories and compile affected ENGINE TU/link/ASan. Preserve private shared review patches; language availability/fallback/restart, reference/export/pure/checksum policy and full Windows/game acceptance remain later finite parts, not a reason to repeat closed GUI/hardware grids.
