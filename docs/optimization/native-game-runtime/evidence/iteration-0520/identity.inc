/* Protocol 61 separates the legacy 1..3 IDs from map model indices.
 * The low byte of a tagged value is the exact nonzero CS_MODELS slot. */
enum { COD1_VIEW_MAP_TAG=256, COD1_VIEW_MAP_BITS=9 };
static int Cod1ViewMapSlot(int value){
    return value>COD1_VIEW_MAP_TAG&&value<2*COD1_VIEW_MAP_TAG?value-COD1_VIEW_MAP_TAG:0;
}
static int Cod1ViewLeafBytes(const char *text,size_t capacity){
    size_t n=0;unsigned char c;if(!text||!*text||!capacity)return 0;
    while((c=(unsigned char)*text++)!=0){
        if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='-')||++n>=capacity)return 0;
    }
    return 1;
}
static const char *Cod1ViewMapLeaf(const char *name){
    int i;
    if(!name)return NULL;
    for(i=0;i<6;i++)if(name[i]!="xmodel"[i]&&name[i]!="XMODEL"[i])return NULL;
    if(name[6]!='/'&&name[6]!='\\')return NULL;
    return Cod1ViewLeafBytes(name+7,64-7)?name+7:NULL;
}
