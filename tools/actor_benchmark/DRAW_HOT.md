# Identifying long renderer calls

Build the Windows campaign with `--actor-profile --actor-hot`. The usual
`ab_profile` controls still select the active measurement window. Use a fresh
home folder for every trial. Existing traces are never overwritten.

The hot build writes `main/actor_draw.jsonl` alongside `actor_profile.bin`.
Use the following command to match each event to a sealed frame and list the
ten most expensive draws and same-frame changes.

```powershell
python -B tools/actor_benchmark/draw_report.py <home>/main/actor_profile.bin --from-ms 119400 --until-ms 125350
```

The example window uses the Follow trial with a 117300 ms clock offset. Omit
both bounds to inspect the full capture. A missing footer, overflow, unmatched
frame, or missing per-frame peak makes the check fail. The sidecar uses the
same duration as the existing `R_DrawElements` profile scope. Its times are
CPU-side elapsed times. Deferred rendering and driver synchronization can
charge a stall to a later call. A long draw does not establish a shader
compiler bottleneck or a GPU execution time.

Each event represents one call. A peak lasts at least 2 ms. A change marks
the first drawn variant of an actor part with a different LOD or model handle
from the preceding frame for the same owner, generation and epoch. The first
appearance of a part is silent unless expensive. Multiple triggers for one
draw produce one event. The report ranks only recorded peaks.

- `frame` and `time_ms` match the binary frame. `view_ms` comes from the
  rendered view and `sample` from the actual actor pose. `ordinal` is the
  one-based draw number inside that frame.
- `material`, `shader`, zero-based `stage`, `pass`, `state` and `fog`
  describe the effective batch. Wire, fog and dynamic light passes use stage
  -1. `tex_cache` shows renderer cache entries for the first two texture
  units. `images` lists registered images matching those IDs. Idle texture
  units can retain old bindings. No GL query, finish or readback is issued.
- `batch_actors` lists contributing actor surfaces in tessellation order,
  including XModel names, owner, part, LOD, local surface, registered shader
  and index counts. Several parts and entities can share one draw. Never
  charge its full time to every model. `context_model` is the current
  backend entity only, which can differ from earlier merged inputs.
- `coverage=actor` means the listed actor inputs account for every index.
  `actor_and_other` indicates additional unattributed geometry.
  `no_actor_source` can include world or HUD geometry. `batch_only`
  indicates a subset pass such as a dynamic light. The contributing
  surfaces describe the full batch and cannot identify the exact subset.

The sidecar watches the synchronous foreground renderer. Other thread calls
are excluded by the existing profiler. Per frame it retains 8192 source
slots, up to 128 events including at most 64 change-only events, and up to
16 actor contributors per event. The footer exposes drops. JSON formatting
and writes occur after frame timing closes. The hot profile can perturb
timings. Use separate uninstrumented trials for performance comparisons.
