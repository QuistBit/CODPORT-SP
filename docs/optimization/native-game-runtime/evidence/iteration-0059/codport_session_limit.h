/* Authored finite-session parser, shared verbatim by Sample and offline tests. */
#ifndef CODPORT_SESSION_LIMIT_H
#define CODPORT_SESSION_LIMIT_H
#include <stddef.h>
#include <wchar.h>
#define CODPORT_SESSION_MINIMUM 60U
#define CODPORT_SESSION_MAXIMUM 7200U
#define CODPORT_SESSION_DEFAULT 180U
static int codport_parse_session_limit(const wchar_t* text, size_t length, unsigned* seconds)
{
    unsigned value = 0;
    size_t i;
    if (!seconds) return 0;
    if (!text) {
        if (length != 0) return 0;
        *seconds = CODPORT_SESSION_DEFAULT;
        return 1;
    }
    if (length < 2 || length > 4 || text[0] == L'0') return 0;
    for (i = 0; i < length; ++i) {
        unsigned digit;
        if (text[i] < L'0' || text[i] > L'9') return 0;
        digit = (unsigned)(text[i] - L'0');
        if (value > (CODPORT_SESSION_MAXIMUM - digit) / 10U) return 0;
        value = value * 10U + digit;
    }
    if (value < CODPORT_SESSION_MINIMUM || value > CODPORT_SESSION_MAXIMUM) return 0;
    *seconds = value;
    return 1;
}
#endif
