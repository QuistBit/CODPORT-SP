# Состояние Native NPC & AI Architecture Restoration

В отдельном кандидате проверены резерв дерева Actor и отзыв временных дескрипторов. Номер кадра задавал компонент. Сквозной допуск от VM и восстановление движения остаются открытыми. [E0392](../native-game-runtime/evidence/iteration-0390/README.md)

Текущий этап охватывает естественный Training → us_intro → запуск исходного сценария Pathfinder. Затем требуется ревизия патчей, последовательная интеграция доказанных архитектурных решений и воспроизводимая рабочая сборка. Состояние игры и SHA ведутся в основном разделе. [Native Campaign Restoration](../native-game-runtime/STATE.md)

Training завершён, исходный брифинг загрузил карту Pathfinder. Запуск её сценария ещё предстоит подтвердить через штатный профиль GAME. [Граница перехода](../native-game-runtime/evidence/iteration-0336/README.md)

Прямой диагностический запуск Pathfinder прошёл допуск `teleport` и выявил следующий рубеж подготовки `BeginPrediction` в сценарии смерти Actor. Выполнение исходного Pathfinder и приёмка предикции ещё открыты. [E0390](../native-game-runtime/evidence/iteration-0388/README.md)

Составлен исходный инвентарь NPC и AI. Его полнота и соответствие подсистем остаются открытыми. [Инвентарь](NPC_AI_SYSTEM_INVENTORY.json) · [Аудит](NPC_AI_ARCHITECTURE_AUDIT.md)
