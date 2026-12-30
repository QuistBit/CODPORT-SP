#ifndef BG_COD1_ASSET_PATH_H
#define BG_COD1_ASSET_PATH_H
#include <stddef.h>
#include <string.h>
/* No absolute path, backslash, empty/dot traversal segment, control byte or
 * filesystem metacharacter. Resource spelling remains caller-owned data. */
static int C1AssetPath(const char *s, size_t capacity, int parts) {
    size_t i, start;
    unsigned char c;
    if (!s || !s[0] || !memchr(s, 0, capacity)) return 0;
    start = 0;
    for (i = 0; ; ++i) {
        c = (unsigned char)s[i];
        if (!c || c == '/') {
            if (i == start || (i - start == 1 && s[start] == '.') ||
                (i - start == 2 && s[start] == '.' && s[start + 1] == '.'))
                return 0;
            if (!c) break;
            start = i + 1;
        } else if (parts && c == ' ') {
            /* The serialized LOD name is one NUL-terminated asset name.
             * Keep interior spaces verbatim, never trim a component. */
            if (i == start || !s[i+1] || s[i+1] == '/') return 0;
        } else if (c < 33 || c > 126 || c == '\\' || c == ':' ||
                   c == '*' || c == '?' || c == '"' || c == '<' ||
                   c == '>' || c == '|') return 0;
    }
    return 1;
}

#endif
