"""Verify live ZIP cursors using only synthetic archives and the real VFS paths."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

import run_opt_sound_archive_cache_test as base

PROBE = r"""
enum { MEMBER_BYTES = 98304 };
static const char *entry[] = {"sound/a.wav","other/b.dat","other/c.dat"};
static unz_s *cursor(int fd) {
    assert(fd>0 && fsh[fd].zipFile);
    return (unz_s *)fsh[fd].handleFiles.file.z;
}
static int acquire(const char *name,int n,int unique) {
    fileHandle_t f=0;
    assert(FS_FOpenFileRead(name,&f,unique)==n && f);
    assert(cursor(f) && fsh[f].handleFiles.unique==unique);
    return f;
}
static void consume(int fd,int kind,int start,int length) {
    int i;
    static unsigned char block[MEMBER_BYTES];
    assert(unztell(cursor(fd))==start);
    assert(FS_Read(block,length,fd)==length);
    for(i=0;i<length;++i)assert(block[i]==(unsigned char)(67*(start+i)+11+37*kind));
    assert(unztell(cursor(fd))==start+length);
    assert(unzeof(cursor(fd))==(start+length==MEMBER_BYTES));
}
static void independent(int f,int g){
    assert(cursor(f)!=cursor(g));
    assert(cursor(f)->file!=cursor(g)->file);
    assert(!cursor(f)->pfile_in_zip_read ||
        cursor(f)->pfile_in_zip_read!=cursor(g)->pfile_in_zip_read);
}
static void order(int ua,int ub,int reverse,int kind) {
    int f,g,h;
    const unz_s *s;
    unz_s saved;
    long pos;
    f=acquire(entry[0],MEMBER_BYTES,ua);
    s=cursor(f);
    assert((s==fs_searchpaths->pack->handle)==!ua);
    consume(f,0,0,17);
    saved=*s;pos=ftell(s->file);
    watchMember=saved.pfile_in_zip_read;
    g=acquire(entry[kind],MEMBER_BYTES,ub);
    watchMember=NULL;
    independent(f,g);
    assert(s->pfile_in_zip_read==saved.pfile_in_zip_read);
    assert(s->pos_in_central_dir==saved.pos_in_central_dir);
    assert(s->cur_file_info.crc==saved.cur_file_info.crc && pos==ftell(s->file));
    consume(g,kind,0,29);
    consume(f,0,17,66000);
    consume(g,kind,29,68000);
    FS_FCloseFile(reverse?g:f);
    h=acquire(entry[2],MEMBER_BYTES,qfalse);
    independent(h,reverse?f:g);
    consume(h,2,0,MEMBER_BYTES);
    FS_FCloseFile(h);
    if(reverse)consume(f,0,66017,MEMBER_BYTES-66017);
    else consume(g,kind,68029,MEMBER_BYTES-68029);
    FS_FCloseFile(reverse?f:g);
    assert(!((unz_s *)fs_searchpaths->pack->handle)->pfile_in_zip_read);
}
static void exercise_cursor(const char *pak,int legacy) {
    int a,b,r,i,f,g,h,n=0;
    char byte;
    unz_s *shared;
    mount(pak);
    shared=fs_searchpaths->pack->handle;
    if(legacy==1 || legacy==2) {
        order(qfalse,legacy==1,qfalse,1);
        assert(!"expected the old shallow copy before closing a borrowed member");
    }
    for(a=0;a<2;++a)for(b=0;b<2;++b)for(r=0;r<2;++r)for(i=0;i<3;++i){
        order(a,b,r,i);++n;
    }
    /* Rejecting an extra shared open must leave the borrower live. */
    f=acquire(entry[0],MEMBER_BYTES,qfalse);
    consume(f,0,0,73);
    failReopen=1;
    g=-1;
    assert(FS_FOpenFileRead(entry[1],&g,qfalse)==-1 && !g);
    failReopen=0;
    /* A failed directory read leaves stale metadata in a copied unz_s.
     * Honor current_file_ok even when the positioning API reports UNZ_OK. */
    failPosition=1;
    for(i=0;i<2;++i){
        g=-1;
        if(FS_FOpenFileRead(entry[1],&g,i)!=-1 || g){
            fprintf(stderr,"shared length reused\n");exit(73);
        }
        assert(unztell(cursor(f))==73);
    }
    failPosition=0;
    g=acquire(entry[1],MEMBER_BYTES,qfalse);
    independent(f,g);FS_FCloseFile(g);
    consume(f,0,73,MEMBER_BYTES-73);FS_FCloseFile(f);
    /* Even unsupported members occupy their cursor until the caller closes. */
    f=acquire("other/unsupported.dat",512,qfalse);
    assert(cursor(f)==shared && !shared->pfile_in_zip_read);
    for(i=0;i<2;++i){
        g=acquire(entry[0],MEMBER_BYTES,i);independent(f,g);
        consume(g,0,0,27);
        assert(FS_Read(&byte,1,f)==UNZ_PARAMERROR);
        FS_FCloseFile(g);
    }
    FS_FCloseFile(f);
    /* One cursor per pack, with independent lifetime and shutdown. */
    f=acquire(entry[0],MEMBER_BYTES,qfalse);assert(cursor(f)==shared);
    mount(pak);
    g=acquire(entry[0],MEMBER_BYTES,qfalse);
    assert(cursor(g)==fs_searchpaths->pack->handle);independent(f,g);
    consume(f,0,0,17);consume(g,0,0,59);
    int overflow=acquire("other/empty.dat",0,qfalse);
    independent(g,overflow);assert(unzeof(cursor(overflow)));
    /* Direct unique streams span restarts. A positive fileSize is the
     * existing FS_FOpenFileByMode ownership convention. */
    h=acquire(entry[2],MEMBER_BYTES,qtrue);independent(f,h);independent(g,h);
    int stored=acquire(entry[1],MEMBER_BYTES,qtrue);
    int unread=acquire(entry[0],MEMBER_BYTES,qtrue);
    int empty=acquire("other/empty.dat",0,qtrue);
    int byMode=acquire(entry[0],MEMBER_BYTES,qtrue);
    fsh[byMode].fileSize=MEMBER_BYTES;
    consume(h,2,0,1234);consume(stored,1,0,65488);
    unz_s *openH=cursor(h),*openStored=cursor(stored),*openUnread=cursor(unread),*openEmpty=cursor(empty);
    FS_Shutdown(qfalse);
    if(!fsh[h].zipFile || !fsh[stored].zipFile || !fsh[unread].zipFile || !fsh[empty].zipFile){
        fprintf(stderr,"raw owner prematurely closed\n");exit(72);
    }
    assert(cursor(h)==openH && cursor(stored)==openStored &&
           cursor(unread)==openUnread && cursor(empty)==openEmpty);
    for(i=1;i<MAX_FILE_HANDLES;++i){
        if(i==h || i==stored || i==unread || i==empty)continue;
        assert(!fsh[i].zipFile && !fsh[i].handleFiles.file.o);
    }
    assert(closedZips==reopenedZips+2-4);
    mount(pak);
    f=acquire(entry[1],MEMBER_BYTES,qfalse);
    independent(f,h);independent(f,stored);independent(f,unread);
    consume(f,1,0,21);
    consume(stored,1,65488,MEMBER_BYTES-65488);
    consume(h,2,1234,MEMBER_BYTES-1234);
    consume(unread,0,0,MEMBER_BYTES);
    assert(unzeof(cursor(empty)));
    FS_FCloseFile(stored);FS_FCloseFile(empty);
    FS_FCloseFile(h);FS_FCloseFile(unread);
    consume(f,1,21,MEMBER_BYTES-21);
    FS_FCloseFile(f);
    FS_Shutdown(qfalse);
    for(i=1;i<MAX_FILE_HANDLES;++i)assert(!fsh[i].zipFile && !fsh[i].handleFiles.file.o);
    assert(closedZips==reopenedZips+3);
    fprintf(stderr,"orders=%d reopened=%d closed=%d\n",n,reopenedZips,closedZips);
}
"""


def code(parts):
    unit=base.source(parts['files.c'],parts['unzip.c'],parts['unzip.h'],base.read('fs_pack_list_match56.inc'))
    for old,new in (
        ('#define Z_Malloc(n)', 'static void *watchMember;\nstatic int reopenedZips,closedZips,failReopen,failPosition;\n#define Z_Malloc(n)'),
        ('fin=fopen(path,"rb");','if(failReopen)return NULL;++reopenedZips;fin=fopen(path,"rb");'),
        ('fclose(s->file);','++closedZips;fclose(s->file);'),
        ('s->pos_in_central_dir = pos;', 's->pos_in_central_dir = pos;if(failPosition){s->current_file_ok=0;return UNZ_OK;}'),
        # Stop the old path before it could close a still-borrowed member.
        ('// open the file in the zip',r'''if(watchMember && zfi->pfile_in_zip_read==watchMember){
            fprintf(stderr,"shared member would be closed\n");exit(71);
        }'''),
        ('int main(int argc,char **argv){',PROBE+'\nint main(int argc,char **argv){'),
        ('if(!strcmp(argv[1],"negative"))','if(!strcmp(argv[1],"cursor"))exercise_cursor(argv[2],atoi(argv[3]));\n else if(!strcmp(argv[1],"negative"))'),
    ):
        assert old in unit,old
        unit=unit.replace(old,new,1)
    return unit


def test(parts,d,asan,legacy=False):
    exe=base.compile_source(d,code(parts),asan)
    pak=d/'test.pk3'
    with zipfile.ZipFile(pak,'w',zipfile.ZIP_DEFLATED) as z:
        for i,name in enumerate(('sound/a.wav','other/b.dat','other/c.dat')):
            block=bytes((j*67+11+i*37)&255 for j in range(256))
            z.writestr(name,block*384,compress_type=zipfile.ZIP_STORED if i==1 else zipfile.ZIP_DEFLATED)
        z.writestr('other/unsupported.dat',b'A'*512,compress_type=zipfile.ZIP_BZIP2)
        z.writestr('other/empty.dat',b'')
    # Additional controls 3 and 4 are used only with isolated intermediate builds.
    for mode in ([legacy] if legacy in (3,4) else [1,2] if legacy else [0]):
        result=subprocess.run([exe,'cursor',pak,str(mode)],cwd=d,capture_output=True)
        print(result.stderr.decode('utf-8','replace')[:1400].strip(),flush=True)
        if legacy==3:
            assert result.returncode==72 and b'raw owner prematurely closed' in result.stderr
        elif legacy==4:
            assert result.returncode==73 and b'shared length reused' in result.stderr
        elif legacy:
            assert result.returncode==71 and b'shared member would be closed' in result.stderr
        else:
            result.check_returncode()
            assert b'orders=24 ' in result.stderr


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    parser.add_argument('--legacy',action='store_true',help='observe old borrowed-member alias before it is released')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        test({p:base.read(p) for p in ('files.c','unzip.c','unzip.h')},Path(work),args.asan,args.legacy)


if __name__=='__main__':
    main()
