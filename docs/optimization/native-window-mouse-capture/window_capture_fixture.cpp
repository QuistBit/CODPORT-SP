// Authored bounded native API witness. No GAME emulation, keys, or screenshots.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

struct CaptureState { HWND window{}; RECT rect{}; bool clipped{}, origin{}; POINT center{}; };
struct Check { const char* name; bool pass; std::string facts; };
static ULONGLONG started;
static HANDLE finished;
static std::filesystem::path output;
static CRITICAL_SECTION watchdogLock;
static RECT watchdogClip;
static bool watchdogClipped;

static bool Equal(const RECT& a, const RECT& b) { return EqualRect(&a, &b) != FALSE; }
static RECT VirtualRect() {
    RECT r{GetSystemMetrics(SM_XVIRTUALSCREEN), GetSystemMetrics(SM_YVIRTUALSCREEN), 0, 0};
    r.right = r.left + GetSystemMetrics(SM_CXVIRTUALSCREEN);
    r.bottom = r.top + GetSystemMetrics(SM_CYVIRTUALSCREEN); return r;
}
static std::string RectJSON(const RECT& r) {
    std::ostringstream s; s << '[' << r.left << ',' << r.top << ',' << r.right << ',' << r.bottom << ']'; return s.str();
}
static void TrackClip(bool applied, const RECT& r) {
    EnterCriticalSection(&watchdogLock); watchdogClip = r; watchdogClipped = applied; LeaveCriticalSection(&watchdogLock);
}
static bool Eligible(HWND h) {
    return h && IsWindow(h) && !IsIconic(h) && GetForegroundWindow() == h;
}
static void Release(CaptureState& s) {
    RECT now{};
    if (s.clipped && GetClipCursor(&now) && Equal(now, s.rect) && ClipCursor(nullptr)) TrackClip(false, RECT{});
    if (s.window && GetCapture() == s.window) ReleaseCapture();
    s = CaptureState{};
}
static bool ClientScreen(HWND h, RECT& r, int& mapped, DWORD& error) {
    if (!GetClientRect(h, &r)) return false;
    SetLastError(ERROR_SUCCESS); mapped = MapWindowPoints(h, nullptr, reinterpret_cast<POINT*>(&r), 2);
    error = GetLastError();
    return (mapped != 0 || error == ERROR_SUCCESS) && r.right > r.left && r.bottom > r.top;
}
static bool Center(CaptureState& s) {
    POINT p{};
    return Eligible(s.window) && SetCursorPos(s.center.x, s.center.y) && GetCursorPos(&p)
        && p.x == s.center.x && p.y == s.center.y && Eligible(s.window);
}
static bool Maintain(CaptureState& s, HWND h) {
    if (!Eligible(h)) { Release(s); return false; }
    RECT r{}, current{}; int mapped = 0; DWORD error = ERROR_SUCCESS;
    if (!ClientScreen(h, r, mapped, error)) { Release(s); return false; }
    if (s.window == h && s.clipped && Equal(s.rect, r) && GetCapture() == h
        && GetClipCursor(&current) && Equal(current, r)) return true;
    Release(s);
    if (!Eligible(h)) return false;
    s.window = h; s.rect = r; s.center = POINT{r.left + (r.right-r.left)/2, r.top + (r.bottom-r.top)/2};
    SetCapture(h);
    if (GetCapture() != h || !Eligible(h)) { Release(s); return false; }
    s.clipped = ClipCursor(&r) != FALSE;
    if (s.clipped) TrackClip(true, r);
    if (!s.clipped || !GetClipCursor(&current) || !Equal(current, r) || !Center(s)) { Release(s); return false; }
    s.origin = false; return true;
}
static bool Poll(CaptureState& s, int& dx, int& dy) {
    dx = dy = 0; POINT p{}; const bool previous = s.origin;
    if (!Eligible(s.window) || !GetCursorPos(&p) || !Center(s)) { Release(s); return false; }
    s.origin = true;
    if (previous) { dx = p.x-s.center.x; dy = p.y-s.center.y; }
    return true;
}
static bool Pump(DWORD ms) {
    const ULONGLONG until = GetTickCount64() + ms;
    do {
        MSG m{}; while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) {
            if (m.message == WM_QUIT) return false; TranslateMessage(&m); DispatchMessageW(&m);
        }
        if (GetTickCount64() - started >= 9500) return false;
        Sleep(5);
    } while (GetTickCount64() < until);
    return true;
}
static bool Foreground(HWND h) {
    ShowWindow(h, SW_SHOWNORMAL); SetForegroundWindow(h);
    return Pump(120) && Eligible(h);
}
static bool PlaceClient(HWND h, int x, int y) {
    RECT outer{0, 0, 300, 180};
    if (!AdjustWindowRectEx(&outer, WS_OVERLAPPEDWINDOW, FALSE, 0)) return false;
    return SetWindowPos(h, nullptr, x+outer.left, y+outer.top, outer.right-outer.left,
        outer.bottom-outer.top, SWP_NOACTIVATE | SWP_NOZORDER) && Pump(80);
}
static LRESULT CALLBACK WindowProc(HWND h, UINT m, WPARAM w, LPARAM l) {
    if (m == WM_CLOSE) { DestroyWindow(h); return 0; }
    if (m == WM_PAINT) { PAINTSTRUCT p{}; BeginPaint(h, &p); EndPaint(h, &p); return 0; }
    return DefWindowProcW(h, m, w, l);
}
static void WriteReport(const char* status, const char* reason, const std::vector<Check>& checks, ULONGLONG elapsed) {
    std::ofstream f(output, std::ios::trunc);
    f << "{\"fixture\":\"native-window-capture-api-witness\",\"status\":\"" << status
      << "\",\"reason\":\"" << reason << "\",\"pid\":" << GetCurrentProcessId()
      << ",\"elapsed_ms\":" << elapsed << ",\"natural_limit_ms\":10000,\"hard_limit_ms\":20000,"
      << "\"pointer_source\":\"own_fixture_SetCursorPos\",\"checks\":[";
    for (size_t i=0; i<checks.size(); ++i) {
        if (i) f << ',';
        f << "{\"name\":\"" << checks[i].name << "\",\"pass\":" << (checks[i].pass ? "true" : "false")
          << ",\"facts\":" << checks[i].facts << '}';
    }
    f << "]}\n";
}
static DWORD WINAPI Watchdog(void*) {
    if (WaitForSingleObject(finished, 20000) == WAIT_TIMEOUT) {
        if (TryEnterCriticalSection(&watchdogLock)) {
            RECT r{}; if (watchdogClipped && GetClipCursor(&r) && Equal(r, watchdogClip)) ClipCursor(nullptr);
            LeaveCriticalSection(&watchdogLock);
        }
        WriteReport("FAIL", "hard_deadline", {}, 20000);
        TerminateProcess(GetCurrentProcess(), 124);
    }
    return 0;
}
int wmain(int argc, wchar_t** argv) {
    if (argc == 2 && std::wstring(argv[1]) == L"--help") {
        std::cout << "Usage: window_capture_fixture.exe --out ABSOLUTE_FRESH_JSON\n"
            "Native owned-window API checks; natural <=10s, watchdog20s. Requires unconfined input desktop.\n"
            "Exit0 PASS, 1 FAIL, 2 REFUSE, 124 hard deadline. --help creates no windows.\n"; return 0;
    }
    if (argc != 3 || std::wstring(argv[1]) != L"--out") return 2;
    output = argv[2];
    if (!output.is_absolute() || !std::filesystem::is_directory(output.parent_path())) return 2;
    HANDLE reserve = CreateFileW(output.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (reserve == INVALID_HANDLE_VALUE) return 2; CloseHandle(reserve);
    started = GetTickCount64();
    SetProcessDPIAware();
    RECT initial{}, full = VirtualRect();
    if (full.right <= full.left || full.bottom <= full.top || !GetClipCursor(&initial) || !Equal(initial, full)
        || GetSystemMetrics(SM_CXSCREEN)<500 || GetSystemMetrics(SM_CYSCREEN)<350) {
        WriteReport("REFUSE", "initial_clip_or_geometry", {}, GetTickCount64()-started); return 2;
    }
    InitializeCriticalSection(&watchdogLock); finished = CreateEventW(nullptr, TRUE, FALSE, nullptr);
    HANDLE watchdog = finished ? CreateThread(nullptr, 0, Watchdog, nullptr, 0, nullptr) : nullptr;
    if (!watchdog) {
        if (finished) CloseHandle(finished); DeleteCriticalSection(&watchdogLock);
        WriteReport("REFUSE", "watchdog_unavailable", {}, GetTickCount64()-started); return 2;
    }
    HINSTANCE instance = GetModuleHandleW(nullptr); WNDCLASSW cls{};
    cls.lpfnWndProc = WindowProc; cls.hInstance = instance; cls.lpszClassName = L"CODPORT_NativeCaptureWitness";
    cls.hCursor = LoadCursorW(nullptr, IDC_ARROW); RegisterClassW(&cls);
    HWND first = CreateWindowExW(0, cls.lpszClassName, L"Native capture witness A", WS_OVERLAPPEDWINDOW,
        80, 80, 340, 240, nullptr, nullptr, instance, nullptr);
    HWND second = CreateWindowExW(0, cls.lpszClassName, L"Native capture witness B", WS_OVERLAPPEDWINDOW,
        400, 180, 340, 240, nullptr, nullptr, instance, nullptr);
    CaptureState a{}, b{}; std::vector<Check> checks; int result = 1; const char* status = "FAIL"; const char* reason = "api_check";
    if (!first || !second || !Foreground(first)) { result=2; status="REFUSE"; reason="own_foreground_unavailable"; }
    else {
        RECT zero{}, nonzero{}; int zeroMap=1, nonzeroMap=0; DWORD ze=0, ne=0;
        const bool geometry = PlaceClient(first,0,0) && ClientScreen(first,zero,zeroMap,ze)
            && zero.left==0 && zero.top==0 && zeroMap==0 && ze==0 && Maintain(a,first)
            && PlaceClient(first,80,80) && ClientScreen(first,nonzero,nonzeroMap,ne)
            && nonzero.left==80 && nonzero.top==80 && nonzeroMap!=0 && Maintain(a,first);
        RECT now{}; const bool readback = geometry && GetCapture()==first && GetClipCursor(&now) && Equal(now,nonzero) && Center(a);
        checks.push_back({"bordered_client_zero_nonzero_mapping_and_readback",readback,
            "{\"zero_map_return\":"+std::to_string(zeroMap)+",\"zero_error\":"+std::to_string(ze)
            +",\"zero_rect\":"+RectJSON(zero)+",\"nonzero_rect\":"+RectJSON(nonzero)+"}"});
        int firstDx=99,firstDy=99,dx=0,dy=0;
        bool recover = readback && ReleaseCapture() && ClipCursor(nullptr) && Maintain(a,first)
            && Poll(a,firstDx,firstDy) && firstDx==0 && firstDy==0
            && SetCursorPos(a.center.x+20,a.center.y+15) && Poll(a,dx,dy) && dx==20 && dy==15;
        checks.push_back({"transient_release_recovery_and_positive_os_delta",recover,
            "{\"first_delta\":["+std::to_string(firstDx)+","+std::to_string(firstDy)+"],\"next_delta\":["
            +std::to_string(dx)+","+std::to_string(dy)+"]}"});
        const int secondX = std::min(GetSystemMetrics(SM_CXSCREEN)-310, 430);
        bool other = recover && PlaceClient(second,secondX,160) && Foreground(second) && Maintain(b,second);
        RECT secondClip=b.rect; POINT before{},after{}; unsigned rejected=0;
        other = other && GetCursorPos(&before);
        if (other) {
            ShowWindow(first,SW_MINIMIZE);
            for (int i=0; i<20; ++i) { if (!Maintain(a,first)) ++rejected; if (!Pump(10)) {other=false;break;} }
            other = other && Eligible(second) && IsIconic(first) && GetCapture()==second && GetClipCursor(&now)
                && Equal(now,secondClip) && GetCursorPos(&after) && before.x==after.x && before.y==after.y && rejected==20;
        }
        checks.push_back({"foreground_loss_minimize_preserves_second_owned_clip",other,
            "{\"first_rejections\":"+std::to_string(rejected)+",\"second_clip\":"+RectJSON(secondClip)+"}"});
        Release(a); Release(b);
        if (IsWindow(first)) DestroyWindow(first); if (IsWindow(second)) DestroyWindow(second);
        const bool clean = GetCapture()==nullptr && GetClipCursor(&now) && Equal(now,full);
        checks.push_back({"normal_cleanup_capture_released_clip_full_virtual",clean,
            "{\"final_clip\":"+RectJSON(now)+",\"full_virtual\":"+RectJSON(full)+"}"});
        if (readback && recover && other && clean) {result=0;status="PASS";reason="four_native_api_checks";}
    }
    Release(a); Release(b);
    if (IsWindow(first)) DestroyWindow(first); if (IsWindow(second)) DestroyWindow(second);
    if (GetTickCount64()-started>=10000) {result=1;status="FAIL";reason="natural_deadline";}
    WriteReport(status,reason,checks,GetTickCount64()-started);
    SetEvent(finished); WaitForSingleObject(watchdog,1000); CloseHandle(watchdog); CloseHandle(finished);
    DeleteCriticalSection(&watchdogLock); return result;
}
