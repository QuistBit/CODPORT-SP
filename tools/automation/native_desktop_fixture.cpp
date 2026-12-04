// Bounded authored desktop witness. No GAME emulation or credential handling.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <filesystem>
#include <fstream>
#include <string>
#include <cstdlib>

static ULONGLONG started = 0;
static unsigned duration = 180, counter = 0;
static DWORD session = 0;
static ULONGLONG creation = 0;
static std::filesystem::path output;
static LARGE_INTEGER qpcStart{}, qpcFrequency{};
struct InputSample {
    ULONGLONG us;
    unsigned kind, value, asyncMask, queuedMask;
    int x, y, cursorX, cursorY;
    ULONG_PTR wparam;
    DWORD lparam;
    bool foreground, focused, active, sampled, cursorValid;
};
static InputSample input[128]{};
#ifdef CODPORT_FIXTURE_W_WITNESS
static constexpr unsigned inputKindLimit = 11;
#else
static constexpr unsigned inputKindLimit = 9;
#endif
static unsigned inputSize = 0, inputTotal = 0, inputCounts[inputKindLimit]{};
static bool IsWitnessKeyKind(unsigned kind) {
    return kind == 3 || kind == 4
#ifdef CODPORT_FIXTURE_W_WITNESS
        || kind == 9 || kind == 10
#endif
        ;
}
static bool pollKnown = false;
static unsigned pollAsync = 0, pollQueued = 0;

static InputSample SampleInput(HWND window, unsigned kind, int x = -1, int y = -1,
    unsigned value = 0, WPARAM w = 0, LPARAM l = 0) {
    LARGE_INTEGER now{};
    QueryPerformanceCounter(&now);
    bool foreground = GetForegroundWindow() == window;
    InputSample sample{ static_cast<ULONGLONG>((now.QuadPart - qpcStart.QuadPart) * 1000000 / qpcFrequency.QuadPart),
        kind, value, 0, 0, x, y, -1, -1, kind <= 4 || IsWitnessKeyKind(kind) ? w : 0,
        kind <= 4 || IsWitnessKeyKind(kind) ? static_cast<DWORD>(l) : 0, foreground, GetFocus() == window,
        GetActiveWindow() == window, foreground, false };
    if (foreground) {
        sample.asyncMask = ((GetAsyncKeyState(VK_LBUTTON) & 0x8000) ? 1u : 0u)
            | ((GetAsyncKeyState(VK_F8) & 0x8000) ? 2u : 0u);
        sample.queuedMask = ((GetKeyState(VK_LBUTTON) & 0x8000) ? 1u : 0u)
            | ((GetKeyState(VK_F8) & 0x8000) ? 2u : 0u);
#ifdef CODPORT_FIXTURE_W_WITNESS
        // Fixed VK_W (0x57) only, alongside existing LButton/F8. No text/hooks.
        sample.asyncMask |= (GetAsyncKeyState(0x57) & 0x8000) ? 4u : 0u;
        sample.queuedMask |= (GetKeyState(0x57) & 0x8000) ? 4u : 0u;
#endif
        POINT cursor{};
        if (GetCursorPos(&cursor) && ScreenToClient(window, &cursor)) {
            sample.cursorX = cursor.x;
            sample.cursorY = cursor.y;
            sample.cursorValid = true;
        }
    }
    return sample;
}

static void StoreInput(const InputSample& sample) {
    ++inputTotal;
    ++inputCounts[sample.kind];
    if (inputSize < 128) input[inputSize++] = sample;
}

static void Record(const char* status, HWND window) {
    RECT area{};
    GetClientRect(window, &area);
    RECT bounds{};
    GetWindowRect(window, &bounds);
    int x = GetSystemMetrics(SM_XVIRTUALSCREEN), y = GetSystemMetrics(SM_YVIRTUALSCREEN);
    int width = GetSystemMetrics(SM_CXVIRTUALSCREEN), height = GetSystemMetrics(SM_CYVIRTUALSCREEN);
    bool full = bounds.left == x && bounds.top == y
        && bounds.right == x + width && bounds.bottom == y + height;
    std::filesystem::path temporary(output.native() + L".tmp");
    std::ofstream file(temporary, std::ios::trunc);
    file << "{\"fixture\":\"E0057-neutral-desktop\",\"pid\":" << GetCurrentProcessId()
         << ",\"creation_filetime\":\"" << creation << "\""
         << ",\"session_id\":" << session << ",\"counter\":" << counter
         << ",\"elapsed_ms\":" << (GetTickCount64() - started)
         << ",\"foreground\":" << (GetForegroundWindow() == window ? "true" : "false")
         << ",\"maximized\":" << (IsZoomed(window) ? "true" : "false")
         << ",\"full_coverage\":" << (full ? "true" : "false")
         << ",\"width\":" << area.right << ",\"height\":" << area.bottom
         << ",\"status\":\"" << status << "\",\"input_schema\":"
#ifdef CODPORT_FIXTURE_W_WITNESS
         << "2,\"input_scope\":\"LButton,F8,W\",\"witness_w_vk\":87"
#else
         << "1"
#endif
         << ",\"focused\":" << (GetFocus() == window ? "true" : "false")
         << ",\"active\":" << (GetActiveWindow() == window ? "true" : "false")
         << ",\"qpc_frequency\":" << qpcFrequency.QuadPart
         << ",\"input_total\":" << inputTotal << ",\"input_dropped\":" << (inputTotal - inputSize)
         << ",\"input_counts\":[";
    for (unsigned i = 1; i < inputKindLimit; ++i) file << (i == 1 ? "" : ",") << inputCounts[i];
    file << "],\"input_events\":[";
    for (unsigned i = 0; i < inputSize; ++i) {
        const auto& s = input[i];
        file << (i ? "," : "") << "{\"t_us\":" << s.us << ",\"kind\":" << s.kind
             << ",\"value\":" << s.value << ",\"x\":" << s.x << ",\"y\":" << s.y
             << ",\"wparam\":" << s.wparam << ",\"lparam_u32\":" << s.lparam
             << ",\"scan\":" << (IsWitnessKeyKind(s.kind) ? (s.lparam >> 16) & 255u : 0)
             << ",\"extended\":" << (IsWitnessKeyKind(s.kind) ? (s.lparam >> 24) & 1u : 0)
             << ",\"repeat_count\":" << (IsWitnessKeyKind(s.kind) ? s.lparam & 65535u : 0)
             << ",\"previous_down\":" << (IsWitnessKeyKind(s.kind) ? (s.lparam >> 30) & 1u : 0)
             << ",\"released\":" << (IsWitnessKeyKind(s.kind) ? (s.lparam >> 31) & 1u : 0)
             << ",\"cursor_client_x\":" << s.cursorX << ",\"cursor_client_y\":" << s.cursorY
             << ",\"cursor_valid\":" << (s.cursorValid ? "true" : "false")
             << ",\"async_mask\":" << s.asyncMask << ",\"queued_mask\":" << s.queuedMask
             << ",\"foreground\":" << (s.foreground ? "true" : "false")
             << ",\"focused\":" << (s.focused ? "true" : "false")
             << ",\"active\":" << (s.active ? "true" : "false")
             << ",\"state_sampled\":" << (s.sampled ? "true" : "false") << "}";
    }
    file << "]}\n";
    file.close();
    if (file) MoveFileExW(temporary.c_str(), output.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
}

static LRESULT CALLBACK WindowProc(HWND hwnd, UINT message, WPARAM w, LPARAM l) {
    // Numeric events from this window only. Other keys/text are never recorded.
    unsigned kind = message == WM_LBUTTONDOWN ? 1u : message == WM_LBUTTONUP ? 2u
        : message == WM_KEYDOWN && w == VK_F8 ? 3u : message == WM_KEYUP && w == VK_F8 ? 4u
#ifdef CODPORT_FIXTURE_W_WITNESS
        : message == WM_KEYDOWN && w == 0x57 ? 9u : message == WM_KEYUP && w == 0x57 ? 10u
#endif
        : message == WM_SETFOCUS ? 5u : message == WM_KILLFOCUS ? 6u : message == WM_ACTIVATE ? 7u : 0u;
    if (kind) {
        StoreInput(SampleInput(hwnd, kind, kind <= 2 ? static_cast<short>(LOWORD(l)) : -1,
            kind <= 2 ? static_cast<short>(HIWORD(l)) : -1, kind == 7 ? LOWORD(w) : 0, w, l));
        Record("running", hwnd);
        if (kind <= 4 || IsWitnessKeyKind(kind)) return 0;
    }
    if (message == WM_DISPLAYCHANGE) {
        SetWindowPos(hwnd, HWND_TOPMOST, GetSystemMetrics(SM_XVIRTUALSCREEN),
            GetSystemMetrics(SM_YVIRTUALSCREEN), GetSystemMetrics(SM_CXVIRTUALSCREEN),
            GetSystemMetrics(SM_CYVIRTUALSCREEN), SWP_NOACTIVATE);
        return 0;
    }
    if (message == WM_TIMER) {
        if (w == 2) {
            if (GetForegroundWindow() != hwnd) { pollKnown = false; return 0; }
            auto sample = SampleInput(hwnd, 8, -1, -1, pollKnown ? 0u : 1u);
            if (!pollKnown || sample.asyncMask != pollAsync || sample.queuedMask != pollQueued) {
                StoreInput(sample);
                Record("running", hwnd);
            }
            pollAsync = sample.asyncMask;
            pollQueued = sample.queuedMask;
            pollKnown = true;
            return 0;
        }
        if (w != 1) return 0;
        ++counter;
        Record("running", hwnd);
        InvalidateRect(hwnd, nullptr, FALSE);
        if (GetTickCount64() - started >= static_cast<ULONGLONG>(duration) * 1000)
            DestroyWindow(hwnd);
        return 0;
    }
    if (message == WM_PAINT) {
        PAINTSTRUCT paint{};
        HDC dc = BeginPaint(hwnd, &paint);
        RECT area{};
        GetClientRect(hwnd, &area);
        HBRUSH bg = CreateSolidBrush(RGB(16, 24, 40));
        FillRect(dc, &area, bg);
        DeleteObject(bg);
        const COLORREF markers[] = { RGB(10,20,30), RGB(40,50,60), RGB(70,80,90), RGB(100,110,120) };
        RECT corners[] = { {0,0,16,16}, {area.right-16,0,area.right,16},
            {0,area.bottom-16,16,area.bottom}, {area.right-16,area.bottom-16,area.right,area.bottom} };
        for (int i = 0; i < 4; ++i) {
            HBRUSH marker = CreateSolidBrush(markers[i]);
            FillRect(dc, &corners[i], marker);
            DeleteObject(marker);
        }
        const COLORREF colors[] = { RGB(220,60,60), RGB(40,190,90), RGB(60,120,240) };
        for (int i = 0; i < 3; ++i) {
            RECT band{20 + i*160, 110, 160 + i*160, 210};
            HBRUSH brush = CreateSolidBrush(colors[(i + counter) % 3]);
            FillRect(dc, &band, brush);
            DeleteObject(brush);
        }
        SetBkMode(dc, TRANSPARENT);
        SetTextColor(dc, RGB(245, 245, 245));
#ifdef CODPORT_FIXTURE_W_WITNESS
        std::wstring title = L"CODPORT-SP E0062 / W KEY INPUT WITNESS";
#else
        std::wstring title = L"CODPORT-SP E0057 / REAL DESKTOP WITNESS";
#endif
        TextOutW(dc, 20, 20, title.c_str(), static_cast<int>(title.size()));
        std::wstring line = L"Session " + std::to_wstring(session) + L"  PID "
            + std::to_wstring(GetCurrentProcessId()) + L"  Counter " + std::to_wstring(counter);
        TextOutW(dc, 20, 55, line.c_str(), static_cast<int>(line.size()));
#ifdef CODPORT_FIXTURE_W_WITNESS
        std::wstring note = L"Only own LButton/F8/W state; no arbitrary keys, text or game resources.";
#else
        std::wstring note = L"Only own LButton/F8 state; no arbitrary keys, text or game resources.";
#endif
        TextOutW(dc, 20, 235, note.c_str(), static_cast<int>(note.size()));
        EndPaint(hwnd, &paint);
        return 0;
    }
    if (message == WM_CLOSE) { DestroyWindow(hwnd); return 0; }
    if (message == WM_DESTROY) {
        KillTimer(hwnd, 1);
        KillTimer(hwnd, 2);
        Record("closed", hwnd);
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hwnd, message, w, l);
}

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE, PWSTR, int) {
    SetProcessDPIAware();
    int argc = 0;
    LPWSTR* argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    if (!argv) return 2;
    bool valid = true;
    for (int i = 1; i < argc; ++i) {
        std::wstring arg = argv[i];
        if (arg == L"--out" && i + 1 < argc) output = argv[++i];
        else if (arg == L"--seconds" && i + 1 < argc) {
            wchar_t* end = nullptr;
            unsigned long number = std::wcstoul(argv[++i], &end, 10);
            if (!end || *end || number < 20 || number > 600) valid = false;
            else duration = static_cast<unsigned>(number);
        } else valid = false;
    }
    LocalFree(argv);
    if (!valid || output.empty() || !output.is_absolute() || std::filesystem::exists(output)
        || !std::filesystem::is_directory(output.parent_path())) return 2;
    std::ofstream preflight(output, std::ios::trunc);
    if (!preflight) return 3;
    preflight.close();
    if (!ProcessIdToSessionId(GetCurrentProcessId(), &session)) return 4;
    FILETIME born{}, ended{}, kernel{}, user{};
    if (!GetProcessTimes(GetCurrentProcess(), &born, &ended, &kernel, &user)) return 4;
    creation = (static_cast<ULONGLONG>(born.dwHighDateTime) << 32) | born.dwLowDateTime;
    if (!QueryPerformanceFrequency(&qpcFrequency) || !QueryPerformanceCounter(&qpcStart)) return 4;
    started = GetTickCount64();
    WNDCLASSW cls{};
    cls.lpfnWndProc = WindowProc;
    cls.hInstance = instance;
    cls.lpszClassName = L"CODPORTSP_E0057_Neutral";
    cls.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    if (!RegisterClassW(&cls)) return 5;
    int width = GetSystemMetrics(SM_CXVIRTUALSCREEN), height = GetSystemMetrics(SM_CYVIRTUALSCREEN);
    if (width <= 0 || height <= 0) return 6;
    HWND window = CreateWindowExW(WS_EX_TOPMOST, cls.lpszClassName,
#ifdef CODPORT_FIXTURE_W_WITNESS
        L"CODPORT-SP desktop fixture E0062 W witness", WS_POPUP,
#else
        L"CODPORT-SP desktop fixture E0057", WS_POPUP,
#endif
        GetSystemMetrics(SM_XVIRTUALSCREEN), GetSystemMetrics(SM_YVIRTUALSCREEN),
        width, height, nullptr, nullptr, instance, nullptr);
    if (!window) return 6;
    ShowWindow(window, SW_SHOWNORMAL);
    SetForegroundWindow(window);
    if (!SetTimer(window, 1, 1000, nullptr)) { DestroyWindow(window); return 7; }
    if (!SetTimer(window, 2, 16, nullptr)) { DestroyWindow(window); return 7; }
    Record("running", window);
    MSG message{};
    int code;
    while ((code = GetMessageW(&message, nullptr, 0, 0)) > 0) {
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
    return code < 0 ? 8 : 0;
}
