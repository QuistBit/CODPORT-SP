/* x86 E0442 stored the private gclient tail immediately after the old
 * 1544-byte PS. Expand before using ANY of the current client's offsets. */
enum { C1_OLD_PS=1544, C1_OLD_CLIENT=2248 };
typedef char C1ClientLayoutCheck[
    offsetof(gclient_t,ps)==0 && offsetof(playerState_t,cod1LinkMode)==C1_OLD_PS &&
    sizeof(playerState_t)==C1_OLD_PS+16 && offsetof(gclient_t,pers)==sizeof(playerState_t) &&
    offsetof(gclient_t,hook)==1928+16 && sizeof(gclient_t)==C1_OLD_CLIENT+16 ? 1 : -1];

static int C1ClientSize(int size) {
    return size==sizeof(gclient_t) || size==C1_OLD_CLIENT;
}

static int C1ClientReadBody(fileHandle_t f,gclient_t *temp,int size) {
    byte *bytes=(byte *)temp;
    int encoded=0;
    if(!C1ClientSize(size))return 0;
    if(ver==10) {
        trap_FS_Read(temp,size,f);
    } else {
        trap_FS_Read(&encoded,sizeof(encoded),f);
        if(encoded<=0 || encoded>(int)sizeof(clientBuf))return 0;
        trap_FS_Read(clientBuf,encoded,f);
        if(C1SaveDecodeBytes(clientBuf,encoded,bytes,size)!=size)return 0;
    }
    if(size==C1_OLD_CLIENT) {
        memmove(bytes+sizeof(playerState_t),bytes+C1_OLD_PS,C1_OLD_CLIENT-C1_OLD_PS);
        memset(bytes+C1_OLD_PS,0,sizeof(playerState_t)-C1_OLD_PS);
    }
    /* Restoring values does not issue a player lifetime or bind a parent. */
    return 1;
}
