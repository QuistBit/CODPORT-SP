/* Match the already-loaded map to its ZIP directory entry without reading
 * it again or retaining its geometry anywhere outside the normal world. */
static int CM_RenderBspMatch(const char *name,const byte *buf,int length) {
    unsigned table[256],crc=~0u;
    char expected[MAX_QPATH],actual[9];
    const char *map=Cvar_VariableString("sv_rtMap");
    int i,j;
    if (!*map) return 1;
    Com_sprintf(expected,sizeof(expected),"maps/%s.bsp",map);
    if (strcmp(expected,name) || !buf || length<272) return 0;
    for (i=0;i<256;i++) {
        unsigned v=(unsigned)i;
        for (j=0;j<8;j++) v=(v>>1)^((v&1)?0xedb88320u:0);
        table[i]=v;
    }
    for (i=0;i<length;i++) crc=table[(crc^buf[i])&255]^(crc>>8);
    Com_sprintf(actual,sizeof(actual),"%08x",~crc);
    return !strcmp(actual,Cvar_VariableString("sv_rtCrc"));
}
