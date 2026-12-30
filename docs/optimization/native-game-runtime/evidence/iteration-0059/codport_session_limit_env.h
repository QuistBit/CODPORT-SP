/* Windows API is supplied by the existing Sample or offline Windows harness. */
#ifndef CODPORT_SESSION_LIMIT_ENV_H
#define CODPORT_SESSION_LIMIT_ENV_H
#include "codport_session_limit.h"
static int codport_read_session_limit(unsigned* seconds, int* used_default)
{
    wchar_t text[6];
    DWORD length;
    DWORD error;
    if (!seconds || !used_default) return 0;
    SetLastError(ERROR_SUCCESS);
    length = GetEnvironmentVariableW(L"CODPORT_RDP_SESSION_SECONDS", text, 6);
    error = GetLastError();
    if (length == 0) {
        if (error != ERROR_ENVVAR_NOT_FOUND) return 0;
        *used_default = 1;
        return codport_parse_session_limit(NULL, 0, seconds);
    }
    if (length > 4) return 0;
    *used_default = 0;
    return codport_parse_session_limit(text, (size_t)length, seconds);
}
#endif
