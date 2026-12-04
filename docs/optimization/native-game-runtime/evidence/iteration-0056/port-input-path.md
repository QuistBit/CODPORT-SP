# Port Windows input source boundary

Read-only audit at parent2052fcdc24d9f3d55105cf6489ef866c43c01446 / src0fe962e5eb7495f8727f177ddc42b0a228895658. This is the current port, not proof of retail CoDSP internals.

- [WndProc438–462](../../../../../src/win32/win_wndproc.c#L438) converts WM mouse-button/move `wParam` masks to IN_MouseEvent. [IN_MouseEvent348–369](../../../../../src/win32/win_input.c#L348) queues changed K_MOUSE1+i SE_KEY edges. Active code does not poll a DirectInput device despite retained declarations.
- [MapKey239–252](../../../../../src/win32/win_wndproc.c#L239) uses scan bits16–23 and extended24 from `lParam`; WM_KEY/SYSKEY handlers472–487 pass that value. VK-only evidence is insufficient.
- [Sys_GetEvent1007–1017](../../../../../src/win32/win_main.c#L1007) pumps messages; [common1774–1791](../../../../../src/qcommon/common.c#L1774) dispatches events; [CL_KeyEvent1784–1826](../../../../../src/client/cl_keys.c#L1784) reaches [UI_KeyEvent6773–6781](../../../../../src/ui/ui_main.c#L6773).
- [Menu_HandleKey3053–3055](../../../../../src/ui/ui_shared.c#L3053) ignores ordinary keyup. Down3096–3101 changes focus, click3104–3120 activates on down only if focused item/cursor rect match, Enter3147–3157 activates focused item. No minimum hold threshold found in this menu path.
- Gameplay differs: timestamped +/- bindings at cl_keys1775–1781/1847–1851 accumulate held milliseconds/frame fractions at cl_input98–103/134–186. This is not a menu threshold.
- [IN_Frame before Com_Frame1281–1284](../../../../../src/win32/win_main.c#L1281) samples GetCursorPos and recenters via win_input187–203/378–387. UI motion/focus follows cl_input415–417 and ui_main6806–6825; WM_MOUSEMOVE handling above uses only buttonmask, not its position.

Inference to test: combined move/click can arrive after a frame's position sample and act against stale UI focus before visible cursor motion. Other hypotheses are malformed buttonmask/scan codes, focus/activation, or tool delivery. Cursor movement and a successful API return alone distinguish none of these. Do not infer the original's behavior or fix production input based solely on this source chain.

The E0058 own-window witness records numeric WM delivery, masks, scan/extended/repeat bits, monotonic timing, focus/activation and sampled held state. Observe actual receipts before another bounded menu action; no blind repeated quickclick or assumed required hold duration.
