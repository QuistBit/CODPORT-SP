# E0037 — actual x86 ABI и original weapon-bank boundary

Read-only review для parent `7eea153f6da40a9f8c7814768ab14178475874c7`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Ни GAME entrypoints, ни target process, ни native fixture этим review не запускались. Проверены offline PDB metadata и original resource bytes только для hashes. Payloads не извлекались на диск и не публикуются. [Pre-native acceptance](acceptance.md) · [Actual PDB types](type-size.json) · [Предыдущие contexts](../iteration-0034/runtime-boundary.md)

## PDB и фактический x86 layout

Existing E0035 ASan `build/native-game-runtime/iteration-0033/final/asan/qagamex86.dll` имеет SHA `472ac3a71bdc44fac5ad53ec452584d525a13a5462b0425c7d768088b0b16860`, 8471552 B. Его local `qagamex86.pdb` — SHA `18081df81be4c88c47f01941d159fa4d8e321dbfd7f12893e8c86c7b61bd73af`, 19869696 B. Independent PE/MSF readback проверил совпадение CodeView/PDB GUID `aadfd7b9-d0a1-4368-90d2-1107b494851c`, age 1. `observer.map` — SHA `377979c28594376f7b511bb6662e666633089a623d3b76071a231e5e0e08b279`, 7041540 B. Immutable E0035 compiler/object/MAP witnesses повторно не публикуются.

[Exact executed generator](resolve_type_sizes.py) вызывает только local DbgHelp symbol-file APIs. `GetCurrentProcess` pseudohandle задаёт symbol namespace с invasion=false; DLL entrypoints не выполняются, target process не открывается. Все шесть named type queries успешны, cleanup успешен. Generator raw SHA `366ab414ab0a6233f9ba3b597aba54d0c141f0ba7d25fe3deb1f76aaea61a212` совпадает с `source_sha256` в JSON. Он использует два pinned E0036 offline helper sources, сохранённых losslessly в [E0036 offline records](../iteration-0034/protocol-and-offline-01.json); для повторения их нужно восстановить в sibling `iteration-0034` перед запуском. Полный PDB остаётся локально.

| Actual PDB type | Size, B | Member offsets |
|---|---:|---|
| `cwDef_t` | 19440 | name 0, text 64, value 16448, number 17440, count 19424, unknown 19428, altIndex 19432, hash 19436 |
| `C1WeaponDefinition` | 19456 | revision 0, count 4, owner 8, bytes 16 |
| `cod1AmmoRegistryCache_t` | 1244544 | valid 0, count 4, revision 8, owners 12, roots 264, definitions 520, receipt 1225240 |
| `cod1AmmoRegistryReceipt_t` | 19300 | weapons 36, ammo 6180, clip 10532, sharedCap 14884, bindings 19236 |
| `cod1AmmoRegistryWeapon_t` | 96 | pickup 12, definitionHash 28, name 32 |
| `cod1AmmoRegistryPool_t` | 68 | name 0, limit 64 |

Два actual `carCurrentCache` static symbols также имеют extent 1244544 B: RVA `0x00d7e000` из `g_cod1_entity_host.obj` и `0x03692b20` из `g_cod1_gsc_test.obj` по pinned MAP. Это два TU-local caches. Field offsets и sizes — actual PDB metadata; direct `_Alignof` property этими APIs не запрашивался. Alignment нового actual-header compiler probe проверяется отдельно, а не объявляется самостоятельным PDB alignment oracle.

Успешный 48-row проход сравнивает `48 × 19440 = 933120` definition bytes. Capacity `CW_MAX_DEFS=63` даёт 1224720 B у cache definitions array; это capacity, не observed row count. Logical compared extents, allocation sizes, physical memory traffic и CPU cost различаются.

## Полный original resource directory

Fresh read всех 16 installed `Main/*.pk3` central directories нашёл ровно 48 direct non-directory `weapons/sp/` members. Все находятся в `pak0.pk3` размером 164229067 B; в других установленных PK3 matching members/overrides не найдено. Все basenames ASCII, flat, длиной до 63 и case-insensitively unique. Это весь installed SP weapon bank без отбора по Training, map scripts или actor usage. Он не означает dynamic usage каждой definition на каждой campaign map. Loose-file VFS precedence этим census не проверяется; component принимает явно объявленные archive inputs.

[CW_EngineList/Read](../../../../../src/game/bg_cod1_weapon_io.h#L34) запрашивают whole `weapons/sp` directory. [Actual CW_LoadOriginalTable](../../../../../src/game/bg_cod1_weapon_table14.inc#L59) проверяет complete list через [C1WN14_Build](../../../../../src/game/bg_cod1_weapon_names14.h#L19), сортирует ASCII uppercase byte order и читает каждый basename. C1WN14 sorting сама не переписывает входные tokens. Однако actual ENGINE [FS_LoadZipFile](../../../../../src/qcommon/files.c#L1942) применяет Q_strlwr к archive names до directory listing. Поэтому fixture runtime NAMES использует lower-case VFS basenames, а ORIGINAL_NAMES и таблица ниже сохраняют ZIP spelling (`BAR`, `FG42`, `tiger_Turret`) как resource metadata. Оба списка имеют тот же case-insensitive sort order. Actual loader должен отдельно доказать parsing/normalization/alt-link acceptance; metadata census не является его runtime PASS.

Таблица ниже содержит actual source-sort order и fresh content SHA. Entry bytes читались в памяти с ZIP CRC verification, payloads не сохранялись. [Exact metadata JSON](resource-bank-metadata.json), SHA `8748bf695515c12ad1ac40aed49499e44d834ebf0a54e4b65e5706675c41bf91`, дополнительно фиксирует CRC32 и central-directory sizes.

| Index | Original member | Bytes | SHA256 |
|---:|---|---:|---|
| 0 | `weapons/sp/30cal` | 4206 | `a3517e61586be284cd82e8439c919c9ecf8ef44858425984b2da41ba3b38e2db` |
| 1 | `weapons/sp/30cal_prone` | 719 | `929214be13d3504c51fea1fcb67385d4beaacdfb99df3b92b2c834817a22154e` |
| 2 | `weapons/sp/30cal_stand` | 719 | `54787fb1aafd99a4f406cd313a8820e310fddd0f1ec34f5f4627059fa504d1a9` |
| 3 | `weapons/sp/BAR` | 4231 | `d9a00f83ad3b8d740007524432fae816fc7179678e5d270a3a18c92d93469f06` |
| 4 | `weapons/sp/BAR_slow` | 4203 | `e0a17c71c95cb6e0190cf857829a476bc9e0bd50cee7a7e089594657f5346f7c` |
| 5 | `weapons/sp/bren` | 4150 | `88614770d28196677c0d028ccc1ea23694b07c50ce3a94ffe40d667fcccac394` |
| 6 | `weapons/sp/colt` | 4148 | `8add9b963dc248b1647c6339d305b02fa798d57e760c29993e173d9de30e6cb5` |
| 7 | `weapons/sp/enfield` | 4414 | `7db7bd1f4ec46dd52987256828c9cd2f9c20c8a6e9e35d5ce3325a4767d2a97e` |
| 8 | `weapons/sp/FG42` | 4196 | `435992da869b76caae8964e0577f26c53c361623a8e9f033141c9598d005ce1c` |
| 9 | `weapons/sp/FG42_Auto` | 4186 | `ad8faf7a78991a9a82dc7fdfe0f22923ff1c871756b70aa97573cb48774ec184` |
| 10 | `weapons/sp/Flak88_Turret` | 354 | `ab34192e1eec8f5196696a9c29f4a18e0883f03cc3de880f0c1261ec18788557` |
| 11 | `weapons/sp/FlakVierling_Turret` | 348 | `441389bd616d1d581d00abe48963da219b691e3a1b6a4e53ce6936366ae429a0` |
| 12 | `weapons/sp/fraggrenade` | 2550 | `e6c9f4d39655dfa315c6caca022699816dba2e28efa0e41f4a0cff0f40bc5409` |
| 13 | `weapons/sp/kar98k` | 4202 | `7e210cdac7e69dee0ece557e12b9779b8bfffdc3115e55f3a90057d268a7820a` |
| 14 | `weapons/sp/kar98k_pavlovsniper` | 4144 | `50f1f2484f21e55d7a28136d43e9dd6a3377cac9ca478c3bb1d0409cfecedf06` |
| 15 | `weapons/sp/kar98k_sniper` | 4528 | `8e6d9ba2e77c84fd52c0ce8d08a7dc069b947fef5a021d86d1b4f3ad34aaa25c` |
| 16 | `weapons/sp/luger` | 4112 | `a21597a3e81f058000b7fefdd0018aa7c15e794755889ebbeb95ef875eda4321` |
| 17 | `weapons/sp/m1carbine` | 4234 | `be783f44565c936a26837fa56e3159f01b976b761e170f1884d245a5c1f521f9` |
| 18 | `weapons/sp/m1carbine_medic` | 4242 | `5cebfb33580bffd81f368cc1bcd860e30b6a81968e76aba09d815a47fe92110c` |
| 19 | `weapons/sp/m1garand` | 4227 | `4e6d1cabe43ff82edf093def579052ca459029ef4a3df903aeaeacd28cf95317` |
| 20 | `weapons/sp/mg42_bipod_duck` | 733 | `657bb67545dfdf2f4fbeaa1011c3966a46bf109b0aab0aa9e9a2dbdec0abbd48` |
| 21 | `weapons/sp/mg42_bipod_prone` | 735 | `92336769e109fd6a5a807d47616b1c77e6bb521376688a4346b7d7861ec0ffa9` |
| 22 | `weapons/sp/mg42_bipod_stand` | 734 | `7c97baa28bb2f6fa59aaf7c26e60129ec66a90f3b5239138e12688ca55565dc7` |
| 23 | `weapons/sp/mg42_bipod_unmanned` | 724 | `1802594c187e14892a4e136fef6035a68ea8e83bc4533d4d744c42e9f7df2d10` |
| 24 | `weapons/sp/mg42_panzerIV_tank` | 697 | `663e922bb007d25f23d7e093952c7cc59365126da03d9d554d0b8c99ee91e25f` |
| 25 | `weapons/sp/mg42_tiger_tank` | 697 | `408e529818c7e47946eb792fc3f5a98101155a78c23d1f8908aa62fa7930125a` |
| 26 | `weapons/sp/MK1britishfrag` | 2530 | `8e764cb38a9a0c287e75a0fb40766dc428f2803cb64cd65524071af45980ffca` |
| 27 | `weapons/sp/mosin_nagant` | 4313 | `b02c362b2824f4302dfdc3923d8ddeca236a9f7e99f013269b10be4b443e5d86` |
| 28 | `weapons/sp/mosin_nagant_sniper` | 4545 | `e70a147be9f2b6199ec1c5cad6b2d7527017e323b94ab7e7d137c910d758c2dd` |
| 29 | `weapons/sp/mp40` | 4079 | `f1438883255d3e0564b137c3e3b15f8235d23a310915d41dfdfa38d46c9db792` |
| 30 | `weapons/sp/mp44` | 4166 | `8ef4b19251bdcc018a01cce4c77feac75fa29f3730eb58efd584c9a499993685` |
| 31 | `weapons/sp/mp44_semi` | 4162 | `f0698997be6ed2dbe8ac6f92d93623562ea5bef9bb30efde5b3d8e210bd040b1` |
| 32 | `weapons/sp/panzerfaust` | 4293 | `52a68b1b37e230f34e2d6ad005eee011ea86fedfa4272b407ed9861c508afcd8` |
| 33 | `weapons/sp/PanzerIV_Turret` | 340 | `3e923c27e0edf2ffc6bec1be43f327d201b649b4009ce437cfb84170c138b38e` |
| 34 | `weapons/sp/ppsh` | 4185 | `50cafa5eaad0df1544597e18b7e9b90f10a2f693b847f8f26efd4cb393b5a894` |
| 35 | `weapons/sp/ppsh_semi` | 4169 | `397cf19a31c53bb64724a6fbd5b7a2645d31c424d3f79bb096237db0498780bb` |
| 36 | `weapons/sp/PTRS41_Antitank_Rifle` | 721 | `7e9cc09f24672cb4857332749a686d92e6e7dc1352c532c9952ad41c419a25d3` |
| 37 | `weapons/sp/RGD-33russianfrag` | 2539 | `c59347524a66df2eecf8200632843c63ba9580a3f156355f281b7c4aab56f052` |
| 38 | `weapons/sp/springfield` | 4531 | `2332c64acf5707b055eb7d91f948a8b81e88c6a41e79a7cdd36c9089782b6f35` |
| 39 | `weapons/sp/stalingrad_ammo` | 3940 | `f27c5e6f6b66fe086adc9d50dcdbeb26acfa46103ddcd968b1996e7d7217b4e5` |
| 40 | `weapons/sp/sten` | 4155 | `4ac05a9fa562bde85d1049ff197fd145f59d45cfd3494b49a06b9554ba4417e7` |
| 41 | `weapons/sp/sten_engineer` | 4131 | `5ca4b91ef13f800d70300f861795ac5178f43fc6ac00cd6270953cdf64821188` |
| 42 | `weapons/sp/Stielhandgranate` | 2654 | `93f333bb267bb24366f9368e92cdd7ec88b2e242be26d08cb0f665bf986c52ca` |
| 43 | `weapons/sp/stuka_guns` | 659 | `9e8c46609295f0f6dcdbcde7ee4bc26151778d6d494e715e9e5cc89fef47f024` |
| 44 | `weapons/sp/t34_Turret` | 335 | `36759e9a4d8f370d6f6395aa832faee231629c35f6bb9534b39ea5ee0ff4d052` |
| 45 | `weapons/sp/thompson` | 4288 | `c86465d0b6eb2b63e5dddb9d203fbc90e5f7a7fabf959c5fe1653c8c86eab7e0` |
| 46 | `weapons/sp/thompson_semi` | 4260 | `1e2832b4701df8103b8fb93486ec5541b2327282e47156ad96abb06d1fbfa6fb` |
| 47 | `weapons/sp/tiger_Turret` | 337 | `5f0c50b7a6362a8f99226659893b3b805e4654be89744ff4fc139bb5ed998d8c` |

## Контракт cost baseline

[CAR_CacheMatches](../../../../../src/game/bg_cod1_ammo_registry.h#L209) проверяет revision/count до и после loop, owner pointer, family root и full definition bytes. [Cod1WeaponMaskCurrent](../../../../../src/game/g_cod1_weapon_mask.inc#L34) проверяет binding/revision/count/owner и full definition bytes всех rows, поскольку earlier dynamic radiantName rows влияют на original first-match dispatch. Family roots он не сравнивает. Поэтому root-only mutation должна отвергать CAR и оставаться допустимой для Mask. Эти predicates не вызывают ENGINE/FS/GSC callbacks и не выделяют память; pure CW getters не дают сертификата для окружающих callback boundaries.

Новый component использует actual whole CW implementation и CAR headers, а Mask replay — exact extracted typedef/arrays/snapshot/current bodies с source-location/SHA proof. Explicit binding input остаётся fixture setup, не actual entity lifecycle. Warm unchanged bank задаёт admitted query domain. CAR_CacheMatches не равен всему CAR_Current: последний дополнительно проверяет receipt и может rebuild. Окружающие Health/ReadEntity/World callbacks этим baseline не исполняются. E0036 contexts доказывают достижимость chain, но не её calls, CPU share или причину timeout.

[Acceptance](acceptance.md) разделяет scoped CPU/wall и whole-child CPU/wall/WS/pagefile. Same N внутри каждой plain/ASan пары и восемь alternating AB/BA pairs на route дают 32 final children. Pilot должен найти общий N на route с faster scoped CPU не менее 0.25 s и predicted slower не более 30 s; child cap 60 s. При несовместимых условиях timing остаётся incomplete. Никакого numerical gain gate или production candidate нет. 0.25 s — 16 квантов process CPU counter при кванте 15.625 ms; raw ranges и paired dispersion важны, маленькие ratios не являются доказанной оптимизацией.

Plain и ASan могут различаться также `/GL`/`/LTCG`, поэтому сравниваются coupled build configurations. Это не изолированное SAN overhead и не original GAME/full-tick estimate. Setup/parsing/snapshot/printing исключены из scoped predicate timing, но остаются в whole-child totals/peaks. Full bytes/owners/revisions/roots остаются проверяемой семантикой; samples не разрешают отключать sanitizer или удалять guards.

## Current source pins

| Source | Raw SHA256 |
|---|---|
| `src/game/bg_cod1_weapondef.h` | `f1d40da4477d84a273d4f20a29b502a52546632b68988ec557f182972eb0bed9` |
| `src/game/bg_cod1_weapon_table14.inc` | `bd7c95d39ecea710997d28e2f5a3acc9d899f7e78fbe75645fe664c46849661f` |
| `src/game/bg_cod1_weapon_names14.h` | `fe06180090d0a79ef5cbeae362f51f9884b4b3d1d28f01bdf541cd66b74402fd` |
| `src/game/g_cod1_weapon_mask.inc` | `bde2d2ed73c9437ca95fce7e9fc44f8ac77e5ed49a5dabbf1ebdcd013b064d34` |
| `src/game/bg_cod1_ammo_registry.h` | `e6ad15811463277f147bbd01b6855072fd310761a42dbf2c0eb41ec93c33e228` |
| `src/game/bg_cod1_weapon_io.h` | `a5eee3ebec9d5477e8cb1401fc6af1e0087b29393c53ea8c6fcbf7d9fcbe5694` |
