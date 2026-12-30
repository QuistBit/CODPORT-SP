import difflib
import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / 'source/freerdp-3.34.1'
patches = []

def edit(relative, transform):
    p = source / relative
    original = p.read_bytes()
    current = original
    backup = root / 'upstream' / relative
    backup.parent.mkdir(parents=True, exist_ok=True)
    if backup.exists():
        prior = json.loads((root / 'probe-patch-receipt.json').read_text())
        if hashlib.sha256(original).hexdigest() != prior['hashes'][relative]:
            raise RuntimeError(f'Unrecognized private changes: {relative}')
        original = backup.read_bytes()
    else:
        backup.write_bytes(original)
    text = original.decode('utf-8')
    candidate = transform(text)
    if candidate == text:
        raise RuntimeError(f'No change: {relative}')
    if candidate.encode('utf-8') != current:
        p.write_text(candidate, encoding='utf-8', newline='')
    patches.extend(difflib.unified_diff(text.splitlines(True), candidate.splitlines(True),
                  fromfile='upstream/' + relative, tofile='probe/' + relative))

def cmake(text):
    marker = '# Pick up other clients'
    assert text.count(marker) == 1
    return text.replace(marker, 'if(WIN32 AND WITH_SAMPLE AND WITH_CLIENT)\n  add_subdirectory(Sample)\nendif()\n\n' + marker)

def sample(text):
    text = text.replace('#include <errno.h>', '#include <errno.h>\n#include <stdlib.h>\n#include <stdint.h>')
    text = text.replace('#include <winpr/synch.h>', '#include <winpr/synch.h>\n#include <winpr/winsock.h>')
    marker = '/* This function is called whenever a new frame starts.'
    assert text.count(marker) == 1
    helper = r'''/* CODPORT authored bounded probe. Export genuine decoded primary pixels only. */
static UINT64 probeLastFrame = 0;
static UINT32 probeFrames = 0;
static void probe_put32(BYTE* p, UINT32 value)
{
    p[0] = (BYTE)value;
    p[1] = (BYTE)(value >> 8);
    p[2] = (BYTE)(value >> 16);
    p[3] = (BYTE)(value >> 24);
}
static BOOL probe_marker(const rdpGdi* gdi, INT32 x, INT32 y, BYTE red, BYTE green, BYTE blue)
{
    const BYTE* p = gdi->primary_buffer + (size_t)y * gdi->stride + (size_t)x * 4;
    /* FreeRDP XRGB32 names byte positions in memory: X, R, G, B. */
    return p[1] == red && p[2] == green && p[3] == blue;
}
static void probe_capture(rdpGdi* gdi)
{
    const char* dir = getenv("CODPORT_RDP_CAPTURE_DIR");
    const char* gate = getenv("CODPORT_RDP_CAPTURE_GATE");
    if (!gate || !*gate)
        return;
    const DWORD gateAttributes = GetFileAttributesA(gate);
    if (gateAttributes == INVALID_FILE_ATTRIBUTES || (gateAttributes & FILE_ATTRIBUTE_DIRECTORY))
        return;
    const UINT64 now = GetTickCount64();
    if (!dir || !*dir || !gdi || !gdi->primary_buffer || probeFrames >= 180 ||
        (probeLastFrame && now - probeLastFrame < 1000))
        return;
    const INT32 width = gdi->width;
    const INT32 height = gdi->height;
    if (width <= 32 || height <= 32 || width > 4096 || height > 4096 ||
        gdi->stride < (UINT32)width * 4 || gdi->dstFormat != PIXEL_FORMAT_XRGB32)
        return;
    /* Neutral-fixture-only acceptance: never export arbitrary desktop or game frames. */
    if (!probe_marker(gdi, 8, 8, 10, 20, 30) ||
        !probe_marker(gdi, width - 8, 8, 40, 50, 60) ||
        !probe_marker(gdi, 8, height - 8, 70, 80, 90) ||
        !probe_marker(gdi, width - 8, height - 8, 100, 110, 120))
        return;
    char name[32768];
    if (snprintf(name, sizeof(name), "%s\\frame-%04u.bmp", dir, probeFrames) < 0 ||
        strlen(name) >= sizeof(name) - 1)
        return;
    FILE* f = NULL;
    if (fopen_s(&f, name, "wb") != 0 || !f)
        return;
    BYTE header[54] = { 'B', 'M' };
    const UINT32 row = (UINT32)width * 4;
    const UINT32 bytes = row * (UINT32)height;
    probe_put32(header + 2, bytes + 54);
    probe_put32(header + 10, 54);
    probe_put32(header + 14, 40);
    probe_put32(header + 18, (UINT32)width);
    probe_put32(header + 22, (UINT32)(-height));
    header[26] = 1;
    header[28] = 32;
    probe_put32(header + 34, bytes);
    BOOL ok = fwrite(header, 1, sizeof(header), f) == sizeof(header);
    BYTE bmpRow[4096 * 4];
    for (INT32 y = 0; ok && y < height; y++)
    {
        const BYTE* input = gdi->primary_buffer + (size_t)y * gdi->stride;
        for (INT32 x = 0; x < width; x++)
        {
            /* BMP BI_RGB stores B, G, R, unused. Convert actual XRGB32 bytes. */
            bmpRow[x * 4] = input[x * 4 + 3];
            bmpRow[x * 4 + 1] = input[x * 4 + 2];
            bmpRow[x * 4 + 2] = input[x * 4 + 1];
            bmpRow[x * 4 + 3] = 0;
        }
        ok = fwrite(bmpRow, 1, row, f) == row;
    }
    if (fclose(f) != 0)
        ok = FALSE;
    if (ok)
    {
        fprintf(stderr, "CODPORT_NEUTRAL_RDP_FRAME %u %d %d\n", probeFrames, width, height);
        probeFrames++;
        probeLastFrame = now;
    }
}

'''
    text = text.replace(marker, helper + marker)
    marker = '\tif (hwnd->invalid->null)\n\t\treturn TRUE;\n\n\treturn TRUE;'
    assert text.count(marker) == 1
    text = text.replace(marker, '\tif (hwnd->invalid->null)\n\t\treturn TRUE;\n\n\tprobe_capture(gdi);\n\treturn TRUE;')
    marker = 'FreeRDP_DeactivateClientDecoding, TRUE'
    assert text.count(marker) == 1
    text = text.replace(marker, 'FreeRDP_DeactivateClientDecoding, FALSE')
    # gdi_init consults this flag while registering its real decoding callbacks.
    late = '\tif (!freerdp_settings_set_bool(context->settings, FreeRDP_DeactivateClientDecoding, FALSE))\n\t\treturn FALSE;\n'
    assert text.count(late) == 1
    text = text.replace(late, '')
    marker = '\tif (!gdi_init(instance, PIXEL_FORMAT_XRGB32))'
    assert text.count(marker) == 1
    text = text.replace(marker, '\t/* Enable decoding before gdi_init registers update callbacks. */\n\tif (!freerdp_settings_set_bool(instance->context->settings, FreeRDP_DeactivateClientDecoding, FALSE))\n\t\treturn FALSE;\n' + marker)
    text = text.replace('With this setting we disable all graphics processing in the library.',
                        'CODPORT probe: retain actual graphics processing in the library.')
    text = text.replace('This allows low resource (client) protocol parsing.',
                        'The authored exporter reads genuine decoded primary framebuffer pixels.')
    marker = '\t/* If the callbacks provide the PEM all certificate options can be extracted, otherwise'
    assert text.count(marker) == 1
    no_redirect = '''\t/* No clipboard, local files/devices or microphone forwarding in this diagnostic. */
\tif (!freerdp_settings_set_bool(settings, FreeRDP_RedirectClipboard, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RedirectDrives, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RedirectPrinters, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RedirectSmartCards, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RedirectSerialPorts, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RedirectParallelPorts, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_AudioCapture, FALSE))
\t\treturn FALSE;
\t/* Request lossless 32-bit bitmap transport so exact authored marker colors are meaningful. */
\tif (!freerdp_settings_set_bool(settings, FreeRDP_SupportGraphicsPipeline, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_RemoteFxCodec, FALSE) ||
\t    !freerdp_settings_set_bool(settings, FreeRDP_NSCodec, FALSE) ||
\t    !freerdp_settings_set_uint32(settings, FreeRDP_ColorDepth, 32))
\t\treturn FALSE;
\n'''
    text = text.replace(marker, no_redirect + marker)
    marker = '\tif (!context)\n\t\tgoto fail;\n\n\t{'
    assert text.count(marker) == 1
    config = '''\tif (!context)
\t\tgoto fail;
\n\t/* Root must supply a private existing config directory; never use another user's RDP store. */
\t{
\t\tconst char* path = getenv("CODPORT_RDP_CONFIG_DIR");
\t\tif (!path || !*path)
\t\t\tgoto fail;
\t\tconst DWORD attr = GetFileAttributesA(path);
\t\tif (attr == INVALID_FILE_ATTRIBUTES || !(attr & FILE_ATTRIBUTE_DIRECTORY))
\t\t\tgoto fail;
\t\tif (!freerdp_settings_set_string(context->settings, FreeRDP_ConfigPath, path))
\t\t\tgoto fail;
\t}
\n\t{'''
    text = text.replace(marker, config)
    marker = '\tint rc = -1;\n\tRDP_CLIENT_ENTRY_POINTS'
    assert text.count(marker) == 1
    text = text.replace(marker, '\tint rc = -1;\n\tWLog_SetStringLogLevel(WLog_GetRoot(), "WARN");\n\tRDP_CLIENT_ENTRY_POINTS')
    marker = '\tRDP_CLIENT_ENTRY_POINTS clientEntryPoints = WINPR_C_ARRAY_INIT;'
    assert text.count(marker) == 1
    caller = '''\tDWORD callerSession = 0;
\tif (!ProcessIdToSessionId(GetCurrentProcessId(), &callerSession))
\t\treturn -1;
\tfprintf(stderr, "CODPORT_RDP_CALLER pid=%lu session_id=%lu (client caller, not target)\\n",
\t        (unsigned long)GetCurrentProcessId(), (unsigned long)callerSession);
'''
    text = text.replace(marker, caller + marker)
    old_init = '''static BOOL tf_client_global_init(void)
{
\treturn freerdp_handle_signals() == 0;
}

/* Optional global tear down */
static void tf_client_global_uninit(void)
{
}'''
    new_init = r'''#if defined(_WIN32)
static BOOL probeWinsockStarted = FALSE;
#endif
static void probe_winsock_cleanup(void)
{
#if defined(_WIN32)
    if (probeWinsockStarted)
    {
        const int status = WSACleanup();
        probeWinsockStarted = FALSE;
        fprintf(stderr, "CODPORT_WINSOCK_CLEANUP status=%d\n", status);
    }
#endif
}
static BOOL tf_client_global_init(void)
{
#if defined(_WIN32)
    WSADATA data = { 0 };
    if (probeWinsockStarted)
        return FALSE;
    const int status = WSAStartup(MAKEWORD(2, 2), &data);
    if (status != 0)
    {
        fprintf(stderr, "CODPORT_WINSOCK_STARTUP_FAILED status=%d\n", status);
        return FALSE;
    }
    probeWinsockStarted = TRUE;
    if (data.wVersion != MAKEWORD(2, 2))
    {
        probe_winsock_cleanup();
        return FALSE;
    }
    fprintf(stderr, "CODPORT_WINSOCK_STARTUP version=%u.%u\n",
            (unsigned)LOBYTE(data.wVersion), (unsigned)HIBYTE(data.wVersion));
#endif
    if (freerdp_handle_signals() != 0)
    {
        probe_winsock_cleanup();
        return FALSE;
    }
    return TRUE;
}

/* Optional global tear down */
static void tf_client_global_uninit(void)
{
    probe_winsock_cleanup();
}'''
    assert text.count(old_init) == 1
    text = text.replace(old_init, new_init)
    marker = '\tfreerdp_client_context_free(context);\n\treturn rc;'
    assert text.count(marker) == 1
    text = text.replace(marker, '\tfreerdp_client_context_free(context);\n\t/* Also cover startup-success/context-allocation-failure before GlobalUninit exists. */\n\tprobe_winsock_cleanup();\n\treturn rc;')
    marker = '\twhile (!freerdp_shall_disconnect_context(instance->context))'
    assert text.count(marker) == 1
    text = text.replace(marker, '\tconst UINT64 probeStart = GetTickCount64();\n' + marker)
    marker = '\t\tnCount = freerdp_get_event_handles(instance->context, handles, ARRAYSIZE(handles));'
    assert text.count(marker) == 1
    text = text.replace(marker, '\t\tif (GetTickCount64() - probeStart >= 180000)\n\t\t{\n\t\t\tfprintf(stderr, "CODPORT_RDP_LIMIT 180 seconds\\n");\n\t\t\tbreak;\n\t\t}\n' + marker)
    marker = 'WaitForMultipleObjects(nCount, handles, FALSE, INFINITE)'
    assert text.count(marker) == 1
    text = text.replace(marker, 'WaitForMultipleObjects(nCount, handles, FALSE, 1000)')
    marker = '\t\tif (status == WAIT_FAILED)'
    assert text.count(marker) == 1
    text = text.replace(marker, '\t\tif (status == WAIT_TIMEOUT)\n\t\t\tcontinue;\n' + marker)
    return text

edit('client/CMakeLists.txt', cmake)
edit('client/Sample/tf_freerdp.c', sample)
(root / 'probe.patch').write_text(''.join(patches), encoding='utf-8', newline='')
receipt = {'purpose': 'Private real FreeRDP headless diagnostic, no GAME/source-repo changes',
    'changes': ['Build Sample on Windows', 'Keep real GDI decoding enabled',
                'Export genuine EndPaint XRGB32 primary framebuffer as BMP only with four neutral-fixture color markers',
                'Disconnect normally after 180 seconds post-connect',
                'Require child-only private CODPORT_RDP_CONFIG_DIR',
                'Disable clipboard, drive/device and microphone forwarding',
                'Default log level WARN; upstream stdin authentication unchanged',
                'Explicit caller PID/session label; not a target-session identity claim',
                'Request lossless 32-bit bitmap RDP transport for exact neutral marker check; does not change game GL',
                'Convert actual FreeRDP XRGB32 memory byte positions to BMP BGRX32',
                'Checked Windows Winsock2.2 process bootstrap before resolver; balanced guarded teardown'],
    'limits': ['180 seconds measured after successful connect; parent must bound authentication/connect',
               'Capture directory, existing gate and four exact marker pixels required; otherwise no screenshots',
               'Max180 frames; at most1 per second',
               'No credentials in agent scope; use upstream stdin auth+certificate fingerprint'],
    'hashes': {p: hashlib.sha256((source/p).read_bytes()).hexdigest()
               for p in ['client/CMakeLists.txt','client/Sample/tf_freerdp.c']}}
(root / 'probe-patch-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
