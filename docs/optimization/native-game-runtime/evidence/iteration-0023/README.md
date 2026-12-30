# E0025 — private64 Look proposal proof

Итерация 0023. Runtime proof E0025 имеет решение **ACCEPTED_BOUNDED_PROPOSAL_PROOF**, NGR-0202. Parent `c5c82906eb58de6b4c63b457a62259c288f074c3`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975` не изменён. Это test-only dense/proposal overlay actual Core, не production patch и не performance experiment. Финальный collector PASS, production_ready=false. Принят только bounded proposal proof, production implementation не готова к публикации. [Runtime proof](proof.json), [критерии до runtime](acceptance.md).

## Проверенный finite scope

Проверяется private64 proposal только для existing native-on same-tick unmounted/non-detached record, frame0/YAW_LIMITS. Full-tree validation, MG/Face/resource guards и прежний final-fence order сохраняются. Captured node/notify/name ranges остаются private даже после reset/retire внутри callback; отдельный proposalStage/proposalBytes защищает весь workspace/header, а не только Look64. Borrowed stage pointers отсоединяются перед cleanup, borrowed triple не освобождается и не возвращается в pool. На успехе публикуются только 64bytes Look и один revision increment после всех проверок. Pointer preservation — намеренное архитектурное отличие от dense replacement, не byte-identical header equivalence.

Контракт ограничен single GAME owner thread и legal public mutation APIs с busy/revision/cancellation. Независимая source-карта проверенных writers не нашла public route, меняющий private generic bytes в обход этих guards. Это bounded map, не универсальная гарантия для любого будущего writer. Raw mutations private nodes/notify/names/header без revision лежат за этим контрактом. [Source boundaries](private-look-proof-boundaries.md), [public writer map](public-writer-map.md).

Собраны 6 configurations: control/proposed×canonical/CPU-quiet/ASan.12 fresh functional children —canonical4/quiet1/ASan1 каждой стороны — выполнили по 24 inherited+32 new cases. Во всех 12 результатах 31 permitted-API case совпали по semantic return, callback order/count и digest. Pointer/clone/privacy architecture facts закреплены отдельно. Один raw_private_writer_counterexample намеренно различает dense и shallow proposal и принят только как expected divergence, не как разрешённое API поведение.

Finite cases включают ready0/ready1, numeric/refusal/no-op limits, callback1/2 revision/reset/retire/reentry/privacy, foreign runtime/catalog/lease, missing owned ranges, tree/frame guards, fallback paths и all32. Callback1 revision bump может быть принят по исходному порядку snapshot. Slot-reuse fault проверяет generation/serial mutation, **не** полный delete/recreate lifecycle. resource_guard отказывает на Build с 0 callbacks; это не доказательство active-resource acquisition. Full outer LookInvoke, VM/Session, Face/resource authorities E15, campaign и полный SV тик остаются за scope.

Sparse importedRevision остаётся старой, как у dense baseline. ActorXAnimAcceptMetadata не добавляется автоматически, отдельный follow-up Acquire должен сохранять прежний reconciliation outcome. Нет обещания rollback уже совершённых внешних callback effects. Вложенный entry, отказавший на busy, не должен очистить guards внешнего вызова. Retire/reset probes captured ranges проверяются внутри того же callback, private pointers не переживают возврата owning Core.

## Результат и provenance

Canonical reports прошли 406 typed negative checks, по 203 для control и proposed. Ещё 12 actual native CLI invocations вернули exit2 с пустыми stdout/stderr: unexpected argument и unsupported benchmark128/1 для каждой из 6 builds. Central15 suites/16 runs PASS. Protocol fault injections проверяют validation gate, не являются production failures. Source/reverse/compiler/binary/resource provenance и cleanup приняты финальным collector. [Central report](central.json), [resource gate](central-resource-dependencies.json).

CPU/wall/peak-memory функциональных процессов сохранены только как run metadata. Конфигурационное имя CPU-quiet и flag `--timing` не превращают finite proof в benchmark. Новый executable не поддерживает benchmark CLI. Не было CPU performance experiment, comparative speed acceptance, новой DLL или zip. E0024 whole-child baseline сохраняет свой прежний scope, его число нельзя вычитать из E0025 functional run ради clone cost или ускорения.

## Итог collector и raw logs

Финальный collector PASS:21 записей бинарников,6 proposal compiler dependency manifests и 9 central dependency manifests,62 raw log records.8 final private resource contexts удалены. Отдельно сохранены 5 superseded dev builds и 4 dev contexts, они не входят в принятую приёмку. Input manifest связывает proof.json builds[].inputs с final/intermediate manifests, actual compiler commands, всеми compiler inputs и hashes. Отдельный несуществующий generated manifest здесь не предполагается. [Validation](validation-summary.json), [decision](decision.json), [input manifest](input-manifest.json), [superseded dev evidence](superseded-dev.json).

В [component logs](component-logs.json) все 124 присутствующих stdout/stderr payloads имеют `encoding=utf-8`, поля `path/sha256/bytes/encoding/content`. Raw bytes восстанавливаются UTF-8-encode поля `content`, затем проверяются length=`bytes` и SHA-256=`sha256` без newline normalization. В этой итерации compressed codec не заявляется. Metadata/results публикуются, коммерческие resource bytes остаются private.

[Proposed private Look patch](proposed-private-look-state.patch) описывает test-only proof overlay. Это не готовый production patch для слепого применения к src. NGR-0203 должен адаптировать generator к actual production source-patched Core и заново связать actual sources/generated fragments/compiler dependencies/binaries. Нельзя повторно наложить нынешние LP_PROPOSED substitutions и объявить полученный overlay настоящим production A/B.

## Воспроизведение

Из корня репозитория в PowerShell/Python3. Новые build/output directories должны быть отдельными и пустыми. Original resources извлекаются приватно, cleanup проверяется. Production sources не меняются: `--proposed` выбирает test-only overlay через LP_PROPOSED=1, control использует LP_PROPOSED=0.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/compare_actor_look_proposals.py --main "$main" --build-root build/look-proposal-repeat/final --output build/look-proposal-repeat/proof.json --canonical-rounds 4
```

Это фактический comparison driver, не timing driver. Он собирает 6 builds в canonical/cpu-quiet/asan × control/proposed, исполняет canonical4/quiet1/ASan1 каждой стороны, проверяет 31 permitted-case differential, expected raw-private-write divergence, negative typed receipts, native CLI refusals и private asset cleanup.

Для отдельного build/run используются следующие реальные runner flags:

```powershell
python tools/tests/run_actor_look_proposal_test.py --main "$main" --build-dir build/look-proposal-single/control
python tools/tests/run_actor_look_proposal_test.py --main "$main" --proposed --build-dir build/look-proposal-single/proposed
python tools/tests/run_actor_look_proposal_test.py --main "$main" --proposed --timing --build-dir build/look-proposal-single/proposed-quiet
python tools/tests/run_actor_look_proposal_test.py --main "$main" --proposed --asan --build-dir build/look-proposal-single/proposed-asan
```

Default runner собирает одну указанную configuration и исполняет **один** functional child:24 inherited cases и 32 proposal cases, включая expected counterexample. Он не запускает tiny benchmark или A/B performance series. CLI `actor-look-proposal.exe benchmark 128 1` намеренно не поддерживается и должен вернуть exit2 без вывода; не использовать его для измерений. Accepted full proof закреплён comparison driver и [actual commands/manifests](proof.json), single runner сам не заменяет весь differential.

Нельзя использовать existing E0024 benchmark runner с proposed test overlay и объявлять это production A/B. Нужен отдельный implementation и acceptance следующего этапа. Functional process metadata можно читать для диагностики завершения и cleanup, но не как сопоставимое handler timing.

## Следующий production gate

Следующий NGR-0203 требует отдельного acceptance.md **до** production patch/timing. Нужны адаптация generator к actual production source-patched Core и exact implementation/source/reverse/semantic/ASan/privacy/import gates и заранее объявленные численные per-cell CPU/wins/memory thresholds с reject/restore правилом. Native-on1/32-owner A/B выполняется с fixed N после pilot≥1CPU с каждого child,8 AB/BA pairs каждой cell. Наивный direct whitelist не разрешён. Full four-module build, bounded graph и archive выполняются только для принятого production изменения. Этот bounded proof сам не является blanket approval такого patch или speed claim. [Writer/lifetime contract](private-look-proof-boundaries.md).
