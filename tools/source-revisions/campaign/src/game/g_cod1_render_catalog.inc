/* Build the page directory once, on an explicitly loaded render_test map.
 * Constrain the working set, including when a hand-edited TSV is malformed.
 * No table is allocated during campaign play. */
typedef struct {
    char zone,slot;
    int page;
    char kind[20],mode[24],name[MAX_QPATH];
} RT_Row;
typedef struct { int offset,link[RT_SLOTS]; unsigned short bytes, rows; } RT_Page;
typedef struct {
    char *text,*links;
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

/* Optional catalog extension. Match the original name and address, so that
 * an old links file cannot silently turn a different row into a passing test.
 * Only one matching slot per page is accepted. Offsets point past a nonempty
 * header, making zero an unambiguous "no association" sentinel. */
typedef struct {
    char zone,slot;
    int page;
    char subject[MAX_QPATH],route[20],model[RT_LABEL_MAX],clip[MAX_QPATH];
} RT_Link;

static int RT_LinkRead(const char *text,RT_Link *link) {
    char line[384],*v[7];
    const char *end=strchr(text,'\n');
    int i,zone,page,slot,n;
    if (!end || end-text>=(int)sizeof(line) || end==text) return 0;
    n=(int)(end-text);
    memcpy(line,text,n); line[n]=0;
    if (line[n-1]=='\r') line[--n]=0;
    v[0]=line;
    for (i=1;i<7;i++) {
        char *cut=strchr(v[i-1],'\t');
        if (!cut) return 0;
        *cut=0; v[i]=cut+1;
    }
    zone=RT_Zone(*v[0]);
    page=RT_Decimal(v[1],0,RT_NUM_PAGES-1,-1);
    slot=RT_Decimal(v[2],0,RT_SLOTS-1,-1);
    if (zone<0 || v[0][1] || page<0 || slot<0 ||
        !RT_SafeName(v[3],sizeof(link->subject)-1) ||
        !RT_SafeName(v[4],sizeof(link->route)-1) ||
        !RT_SafeName(v[5],sizeof(link->model)-1) ||
        !RT_SafeName(v[6],sizeof(link->clip)-1)) return 0;
    link->zone=(char)zone; link->slot=(char)slot; link->page=page;
    strcpy(link->subject,v[3]); strcpy(link->route,v[4]);
    strcpy(link->model,v[5]); strcpy(link->clip,v[6]);
    return (int)(end-text)+1;
}
static int RT_Associate(RT_Catalog *db,char *text,int n) {
    static const char header[]="#render_test_links_v2\n";
    int at=sizeof(header)-1,count=0;
    RT_Row rows[RT_SLOTS];
    if (!db || !db->text || !text || n<=at || n>RT_TSV_LIMIT ||
        memcmp(text,header,at) || text[n] || memchr(text,0,n)) return 0;
    while (at<n) {
        RT_Link x;
        int len=RT_LinkRead(text+at,&x);
        RT_Page *p;
        RT_Row *row;
        if (!len || RT_ReadPage(db,x.zone,x.page,rows)<=x.slot) return 0;
        p=&db->index[(int)x.zone][x.page];
        row=rows+x.slot;
        if (p->link[(int)x.slot] || strcmp(row->name,x.subject)) return 0;
        if (!strcmp(x.route,"rig") || !strcmp(x.route,"suggested_rig")) {
            if (strcmp(row->kind,"xanim") || strcmp(x.subject,x.clip)) return 0;
        } else if (!strcmp(x.route,"actor")) {
            if (strcmp(row->kind,"xmodel") || strcmp(row->mode,"character") ||
                strncmp(x.model,x.subject,strlen(x.subject)) ||
                x.model[strlen(x.subject)]!='|') return 0;
        } else if (strcmp(x.route,"unsupported") &&
                   ((strcmp(x.route,"weapon") && strcmp(x.route,"vehicle")) ||
                    strcmp(row->kind,x.route))) return 0;
        if (strcmp(x.route,"unsupported") && !strcmp(x.model,"-")) return 0;
        p->link[(int)x.slot]=at;
        ++count; at+=len;
    }
    db->links=text;
    return count;
}
static int RT_FindLink(RT_Catalog *db,const RT_Row *row,RT_Link *out) {
    int pos;
    if (!db || !db->links || !row || row->zone<0 || row->zone>=RT_ZONES ||
        row->page<0 || row->page>=db->pages[(int)row->zone] ||
        row->slot<0 || row->slot>=RT_SLOTS) return 0;
    pos=db->index[(int)row->zone][row->page].link[(int)row->slot];
    return pos && RT_LinkRead(db->links+pos,out)>0;
}
