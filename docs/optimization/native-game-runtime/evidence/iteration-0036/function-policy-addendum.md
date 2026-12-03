# E0038 — preserve the selected callable-name policy

Declared before the first native compilation. Module identity and function-name policy are separate. The R95 module canonicalizer's comment about case-sensitive functions describes that layer, not every later opted-in program factory. Actual `callable_name_equal` in gsc_fixture.c uses exact strcmp without names_syntax, and ASCII callable folding with names_syntax. `gsc_program_create_with_names` and its later resource factories enable the latter; Session's selected names path links with the corresponding existing policy.

The production candidate changes neither VM nor Session function-name semantics. Test both actual public factory profiles: function_refs programs must retain exact main/precache/spawner lookup and reject changed-case queries; names programs must retain equivalent handles for MAIN/Precache/SPAWNER. In both profiles canonical module aliases must resolve identically. Record factory/profile-specific results instead of claiming universal function case sensitivity or altering stock function names.

The original stock compile-only source uses the later precache-item factory and remains unmodified. Its function declarations, dependency audit and unresolved-link refusal are diagnostic compilation evidence, not execution authority. No original retail symbol rule is inferred merely from these port program factories.
