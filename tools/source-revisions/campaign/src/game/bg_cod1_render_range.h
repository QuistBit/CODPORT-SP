/* Shared constants and bounded ASCII names for the optional test range.
 * The protocol never travels over the network. The local GAME publishes
 * a table of expected objects. CGAME must still get each actual state
 * through its snapshot and each real handle through normal registration. */
#ifndef BG_COD1_RENDER_RANGE_H
#define BG_COD1_RENDER_RANGE_H
#define RT_SLOTS 8
#define RT_ZONES 9
#define RT_MAX_ROWS (RT_SLOTS * RT_ZONES)
#define RT_LABEL_MAX 160
#define RT_TSV_LIMIT (4*1024*1024)
#define RT_NUM_PAGES 4096
#define RT_PAGE_BYTES 2048
#define RT_HEADER "#render_test_v1\n"

static int RT_BaseName(const char *text) {
    int i;
    for (i=0;text[i];i++) {
        char c=text[i];
        if (!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||
              (c>='0'&&c<='9')||c=='-'||c=='_')) return 0;
    }
    return i>0 && i<48;
}

static int RT_SafeName(const char *s, unsigned limit) {
    unsigned i;
    if (!s || !*s || *s=='/' || strstr(s,"..")) return 0;
    for (i=0; s[i]; i++) {
        unsigned char c=(unsigned char)s[i];
        if (i>=limit || c<32 || c>126 || c=='"' || c=='\\' || c==':' || c==';') return 0;
    }
    return 1;
}
static void RT_Center(int z, float p[3]) {
    p[0]=2048.0f*(z/3-1);
    p[1]=2048.0f*(1-z%3);
    p[2]=0;
}
static int RT_Decimal(const char *s,int low,int high,int otherwise) {
    int value=0,neg=0;
    if (*s=='-') { neg=1; s++; }
    if (!*s) return otherwise;
    while (*s) {
        if (*s<'0' || *s>'9' || value>100000000) return otherwise;
        value=10*value+(*s++-'0');
    }
    if (neg) value=-value;
    return value<low || value>high ? otherwise : value;
}
static int RT_Zone(char c) {
    if (c>='a' && c<='i') return c-'a';
    return c>='A' && c<='I' ? c-'A' : -1;
}
#endif
