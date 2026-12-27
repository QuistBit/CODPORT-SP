/* Build the page directory once, on an explicitly loaded render_test map.
 * Constrain the working set, including when a hand-edited TSV is malformed.
 * No table is allocated during campaign play. */
typedef struct {
    char zone,slot;
    int page;
    char kind[20],mode[24],name[MAX_QPATH];
} RT_Row;
typedef struct { int offset; unsigned short bytes, rows; } RT_Page;
typedef struct {
    char *text;
    int count, pages[RT_ZONES];
    RT_Page index[RT_ZONES][RT_NUM_PAGES];
} RT_Catalog;

static int RT_RowRead(const char *text,int n,RT_Row *row) {
    char line[256],*field[6],*cur;
    int i,zone,page,slot;
    if (n<10 || n>=(int)sizeof(line) || memchr(text,0,n)) return 0;
    memcpy(line,text,n); line[n]=0;
    if (line[n-1]=='\r') line[--n]=0;
    field[0]=line;
    for (i=1;i<6;i++) {
        cur=strchr(field[i-1],'\t');
        if (!cur) return 0;
        *cur=0; field[i]=cur+1;
    }
    zone=RT_Zone(*field[0]);
    page=RT_Decimal(field[1],0,RT_NUM_PAGES-1,-1);
    slot=RT_Decimal(field[2],0,RT_SLOTS-1,-1);
    if (zone<0 || field[0][1] || page<0 || slot<0 ||
        !RT_SafeName(field[3],sizeof(row->kind)-1) || !RT_SafeName(field[4],sizeof(row->mode)-1) ||
        !RT_SafeName(field[5],sizeof(row->name)-1) || strchr(field[3],' ') || strchr(field[4],' ')) return 0;
    row->zone=(char)zone; row->page=page; row->slot=(char)slot;
    strcpy(row->kind,field[3]); strcpy(row->mode,field[4]); strcpy(row->name,field[5]);
    return 1;
}
static int RT_Directory(RT_Catalog *db,char *text,int n) {
    RT_Row r;
    int at=sizeof(RT_HEADER)-1;
    if (n<=at || n>RT_TSV_LIMIT || memcmp(text,RT_HEADER,at)) return 0;
    while (at<n) {
        char *end=memchr(text+at,'\n',n-at);
        int len;
        RT_Page *p;
        if (!end || !RT_RowRead(text+at,(int)(end-text-at),&r)) return 0;
        len=(int)(end-text-at)+1;
        p=&db->index[(int)r.zone][r.page];
        if (!p->rows) {
            if (r.page!=db->pages[(int)r.zone]) return 0;
            db->pages[(int)r.zone]++; p->offset=at;
        }
        if (at!=p->offset+p->bytes || p->rows!=r.slot ||
            p->bytes+len>RT_PAGE_BYTES) return 0;
        p->bytes=(unsigned short)(p->bytes+len); p->rows++; db->count++;
        at+=len;
    }
    db->text=text;
    return db->count!=0;
}
static int RT_ReadPage(RT_Catalog *db,int zone,int page,RT_Row out[RT_SLOTS]) {
    const RT_Page *p;
    const char *cur;
    int left,count=0;
    if (!db || !db->text || zone<0 || zone>=RT_ZONES ||
        page<0 || page>=db->pages[zone]) return 0;
    p=&db->index[zone][page]; cur=db->text+p->offset; left=p->bytes;
    while (left>0 && count<RT_SLOTS) {
        const char *end=memchr(cur,'\n',left);
        if (!end || !RT_RowRead(cur,(int)(end-cur),out+count)) return 0;
        left-=(int)(end-cur)+1; cur=end+1; count++;
    }
    return left==0 && p->rows==count ? count : 0;
}
