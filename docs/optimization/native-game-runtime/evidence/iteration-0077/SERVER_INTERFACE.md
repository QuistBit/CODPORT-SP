# Server-private damage source review

`g_cod1_damage_source.h` добавляет GAME-only NONE/ENTITY/WORLD identity и capture/current helpers. WORLD содержит epoch без slot/generation; не является authority на VM/scheduler/native method.

`GscCombatEventTicket` получил sourceTracked/typed source только внутри GAME. Actual g_combat.c, entity host и gsc_test.c пересобраны согласованно; ticket не является gentity/save/wire/DLL struct. Deferred queue копирует typed identity и очищает borrowed entity addresses.

`g_cod1_combat_capture.inc` и `g_cod1_combat_events.inc` содержат перенесённые настоящие capture/dispatch functions с selected source checks; это не тестовая реализация GAME. Existing public VM/EventValue, module syscalls, GscTurretHost и клиентские интерфейсы не менялись. GAME exports сверены, dllEntry/vmMain сохранены; P9/retail ABI не объявляется завершённым.

Будущие конфликты: server combat ticket/capture, blast queue и native source providers. Нет common/client interface change для отдельного интеграционного patch. VM world value/trigger source поддержка остаётся отдельным этапом. Не объединять ветки автоматически.
