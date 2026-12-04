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
         << ",\"status\":\"" << status << "\"}\n";
    file.close();
    if (file) MoveFileExW(temporary.c_str(), output.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
}

static LRESULT CALLBACK WindowProc(HWND hwnd, UINT message, WPARAM w, LPARAM l) {
    if (message == WM_DISPLAYCHANGE) {
        SetWindowPos(hwnd, HWND_TOPMOST, GetSystemMetrics(SM_XVIRTUALSCREEN),
            GetSystemMetrics(SM_YVIRTUALSCREEN), GetSystemMetrics(SM_CXVIRTUALSCREEN),
            GetSystemMetrics(SM_CYVIRTUALSCREEN), SWP_NOACTIVATE);
        return 0;
    }
    if (message == WM_TIMER) {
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
        std::wstring title = L"CODPORT-SP E0057 / REAL DESKTOP WITNESS";
        TextOutW(dc, 20, 20, title.c_str(), static_cast<int>(title.size()));
        std::wstring line = L"Session " + std::to_wstring(session) + L"  PID "
            + std::to_wstring(GetCurrentProcessId()) + L"  Counter " + std::to_wstring(counter);
        TextOutW(dc, 20, 55, line.c_str(), static_cast<int>(line.size()));
        std::wstring note = L"Authored neutral window; no game resources or input recording.";
        TextOutW(dc, 20, 235, note.c_str(), static_cast<int>(note.size()));
        EndPaint(hwnd, &paint);
        return 0;
    }
    if (message == WM_CLOSE) { DestroyWindow(hwnd); return 0; }
    if (message == WM_DESTROY) {
        KillTimer(hwnd, 1);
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
        L"CODPORT-SP desktop fixture E0057", WS_POPUP,
        GetSystemMetrics(SM_XVIRTUALSCREEN), GetSystemMetrics(SM_YVIRTUALSCREEN),
        width, height, nullptr, nullptr, instance, nullptr);
    if (!window) return 6;
    ShowWindow(window, SW_SHOWNORMAL);
    SetForegroundWindow(window);
    if (!SetTimer(window, 1, 1000, nullptr)) { DestroyWindow(window); return 7; }
    Record("running", window);
    MSG message{};
    int code;
    while ((code = GetMessageW(&message, nullptr, 0, 0)) > 0) {
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
    return code < 0 ? 8 : 0;
}
