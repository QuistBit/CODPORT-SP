"""Exercise unique sound member opens and reads against the actual ENGINE ZIP and VFS code."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile

import run_opt_sound_archive_cache_test as base

PROBE = r"""
static unz_s *member(int fd) {
    assert(fsh[fd].zipFile);
    return (unz_s *)fsh[fd].handleFiles.file.z;
}
static int open_read(const char *path,int n,int unique,int deferred) {
    fileHandle_t f=0;
    int count=opens;
    assert(FS_FOpenFileRead(path,&f,unique)==n && f);
    fsh[f].fileSize=n;
    if(fsh[f].zipFile) {
        unz_s *s=member(f);
        file_in_zip_read_info_s *p=s->pfile_in_zip_read;
        assert(opens==count+unique);
        assert(p && !unztell(s) && unzeof(s)==(n==0));
        assert(FS_Read(NULL,0,f)==0);
        assert((p->read_buffer==NULL)==deferred);
        assert(!!p->stream_initialised==(!deferred && p->compression_method==Z_DEFLATED));
    }
    return f;
}
static void check_bytes(const char *p,int n,int value) {
    int i;
    for(i=0;i<n;++i)assert((unsigned char)p[i]==value);
}
static void exercise_sound(const char *pak) {
    const char *table="soundaliases/main.csv", *wave="sound/test.wav";
    const char *loose="loose/sound/test.wav";
    char a[512],b[512];
    int i,j,f,g,h,prior,now;
    unz_s *s;
    file_in_zip_read_info_s *p;
    mount(pak);mount(NULL);
    assert(!unzReOpen("absent.pk3",fs_searchpaths->next->pack->handle));
    assert(FS_FOpenFileRead("sound/absent.wav",&f,qtrue)==-1 && !f);

    /* Open, query length and close without reading. */
    prior=opens;now=headers;
    for(i=0;i<32;++i) {
        f=open_read(wave,512,1,1);
        FS_FCloseFile(f);
    }
    assert(opens-prior==32 && headers-now==32);
    /* A loose override is authoritative even after a successful archive open. */
    write_loose(loose,'L');
    f=open_read(wave,512,1,0);assert(!fsh[f].zipFile);
    assert(FS_Read(a,512,f)==512);check_bytes(a,512,'L');FS_FCloseFile(f);
    assert(!remove(loose));

    f=open_read(table,512,1,1);
    assert(FS_Read(a,512,f)==512);check_bytes(a,512,'A');
    assert(member(f)->pfile_in_zip_read->stream_initialised);FS_FCloseFile(f);
    prior=decodes;now=packedReads;
    for(i=0;i<32;++i) {
        f=open_read(table,512,1,1);
        assert(FS_Read(a,512,f)==512);
        check_bytes(a,512,'A');
        p=member(f)->pfile_in_zip_read;
        assert(p->read_buffer && !p->stream_initialised);
        assert(unztell(member(f))==512 && unzeof(member(f)) && !FS_Read(a,1,f));
        FS_FCloseFile(f);
    }
    assert(decodes==prior && packedReads-now==32);
    /* A synthetic six full table reads and four length probes at the observed
     * request ratio. Track only bytes requested from the zone allocator. */
    {
        unsigned long long before=zbytes;
        int checks=headers;
        prior=opens;
        for(i=0;i<10;++i) {
            f=open_read(i<6?table:wave,512,1,1);
            if(i<6){assert(FS_Read(a,512,f)==512);check_bytes(a,512,'A');}
            FS_FCloseFile(f);
        }
        assert(headers-checks==10 && opens-prior==10);
        fprintf(stderr,"ten_open_bytes=%llu ",zbytes-before);
    }
    /* A matching member name and lengths cannot bypass reading its current
     * packed bytes. Damage this scratch ZIP's payload and then restore it. */
    {
        long offset;
        int original;
        FILE *out;
        f=open_read(table,512,1,1);p=member(f)->pfile_in_zip_read;
        offset=p->pos_in_zipfile+p->byte_before_the_zipfile;
        FS_FCloseFile(f);
        out=fopen(pak,"r+b");
        assert(out && !fseek(out,offset,SEEK_SET));
        original=fgetc(out);
        assert(original!=EOF && (original&6)!=6 && !fseek(out,offset,SEEK_SET));
        assert(fputc(original|6,out)!=EOF && !fclose(out));
        prior=decodes;
        f=open_read(table,512,1,1);
        assert(FS_Read(a,512,f)==Z_DATA_ERROR && decodes>prior);
        FS_FCloseFile(f);
        out=fopen(pak,"r+b");
        assert(out && !fseek(out,offset,SEEK_SET));
        assert(fputc(original,out)!=EOF && !fclose(out));
        prior=decodes;
        f=open_read(table,512,1,1);
        assert(FS_Read(a,512,f)==512 && decodes==prior);
        check_bytes(a,512,'A');FS_FCloseFile(f);
    }
    /* Short reads do not consume the member or hide an input failure behind a hit. */
    f=open_read(table,512,1,1);s=member(f);
    failRead=1;assert(FS_Read(a,512,f)==UNZ_ERRNO);failRead=0;
    assert(!unztell(s)&&!unzeof(s));
    assert(FS_Read(a,512,f)==512);check_bytes(a,512,'A');
    assert(unzSetCurrentFileInfoPosition(s,fsh[f].zipFilePos)==UNZ_OK);
    assert(unzOpenCurrentFile(s)==UNZ_OK && !unztell(s));
    assert(FS_Read(a,3,f)==3 && FS_Read(a+3,509,f)==509);
    check_bytes(a,512,'A');FS_FCloseFile(f);

    /* Independent cursors within one archive, including a table and a wave. */
    for(i=0;i<2;++i) {
        f=open_read(wave,512,1,1);g=open_read(table,512,1,1);
        h=open_read(wave,512,1,1);
        assert(member(f)!=member(g) && member(f)->file!=member(h)->file);
        assert(FS_Read(a,17,f)==17 && FS_Read(b,31,g)==31);
        assert(FS_Read(a+17,495,f)==495 && FS_Read(b+31,481,g)==481);
        check_bytes(a,512,'W');check_bytes(b,512,'A');
        assert(!unztell(member(h)));
        FS_FCloseFile(i?g:f);
        assert(FS_Read(a,512,h)==512);check_bytes(a,512,'W');
        FS_FCloseFile(h);FS_FCloseFile(i?f:g);
    }
    for(i=0;i<2;i++){
        f=open_read(i?"sound/stored.wav":"sound/big.wav",98304,1,1);
        unsigned x=42;
        for(j=0;j<192;j++) {
            assert(FS_Read(a,512,f)==512);
            for(int k=0;k<512;k++) {
                x=1664525u*x+1013904223u;
                assert((unsigned char)a[k]==(x>>24));
            }
        }
        assert(unzeof(member(f)));FS_FCloseFile(f);
    }
    f=open_read("sound/empty.wav",0,1,0);FS_FCloseFile(f);
    f=open_read("other/test.wav",512,1,0);FS_FCloseFile(f);
    f=open_read("sound/test.txt",512,1,0);FS_FCloseFile(f);
    f=open_read("sound/mix.WAV",512,1,1);FS_FCloseFile(f);
    f=open_read("soundaliases/deep/main.csv",512,1,0);FS_FCloseFile(f);
    f=open_read("soundaliases/main.txt",512,1,0);FS_FCloseFile(f);
    f=open_read(wave,512,0,0);FS_FCloseFile(f);

    /* Preserve the legacy refusal point for unsupported compression and bad local headers. */
    for(i=0;i<2;i++){
        const char *bad=i?"sound/method.wav":"sound/bad.wav";
        assert(FS_FOpenFileRead(bad,&f,qtrue)==512 && f);
        s=member(f);
        assert(!s->pfile_in_zip_read && unzOpenSoundFile(s)==UNZ_BADZIPFILE);
        assert(unzOpenCurrentFile(s)==UNZ_BADZIPFILE);
        assert(FS_Read(a,1,f)==UNZ_PARAMERROR);
        FS_FCloseFile(f);
    }
    FS_Shutdown(qfalse);
    assert(!unzAliasCount && !unzAliasBytes);
    fprintf(stderr,"opens=%d local=%d reads=%d inflate=%d zalloc=%llu\n",opens,headers,packedReads,decodes,zbytes);
}
"""

def fixture(d):
    (d/'loose/sound').mkdir(parents=True,exist_ok=True)
    file=d/'test.pk3'
    x=42
    block=bytearray()
    for _ in range(98304):
        x=(1664525*x+1013904223)&0xffffffff
        block.append(x>>24)
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
        for path in ('soundaliases/main.csv','soundaliases/deep/main.csv','soundaliases/main.txt'):
            z.writestr(path,b'A'*512)
        for path in ('other/test.wav','sound/test.wav','sound/bad.wav','sound/test.txt','sound/mix.WAV'):
            z.writestr(path,b'W'*512)
        z.writestr('sound/empty.wav',b'')
        z.writestr('sound/method.wav',b'W'*512,compress_type=zipfile.ZIP_BZIP2)
        z.writestr('sound/big.wav',block)
        z.writestr('sound/stored.wav',block,compress_type=zipfile.ZIP_STORED)
        assert z.getinfo('sound/big.wav').compress_size>65536
        at=z.getinfo('sound/bad.wav').header_offset
    with file.open('r+b') as handle:
        handle.seek(at)
        handle.write(b'\0')
    return file


def code(parts):
    unit=base.source(parts['files.c'],parts['unzip.c'],parts['unzip.h'],base.read('fs_pack_list_match56.inc'))
    for old,new in (
        ('#define Z_Malloc(n) calloc(1,n)', r'''static unsigned long long zbytes;
static int opens,headers,packedReads;
static void *measure(size_t n){zbytes+=n;return calloc(1,n);}
#define Z_Malloc(n) measure(n)'''),
        ('fin=fopen(path,"rb");','++opens;fin=fopen(path,"rb");'),
        ('if (unzlocal_CheckCurrentFileCoherencyHeader(s,','++headers;if (unzlocal_CheckCurrentFileCoherencyHeader(s,'),
        ('if (failRead || fread(pfile_in_zip_read_info->','++packedReads;if (failRead || fread(pfile_in_zip_read_info->'),
        ('int main(int argc,char **argv){',PROBE+'\nint main(int argc,char **argv){'),
        ('if(!strcmp(argv[1],"negative"))','if(!strcmp(argv[1],"sound"))exercise_sound(argv[2]);\n else if(!strcmp(argv[1],"negative"))'),
    ):
        assert old in unit,old
        unit=unit.replace(old,new,1)
    return unit


def test(parts,d,asan):
    exe=base.compile_source(d,code(parts),asan)
    result=subprocess.run([exe,'sound',fixture(d)],cwd=d,capture_output=True)
    print(result.stderr.decode('utf-8','replace')[:1400].strip(),flush=True)
    result.check_returncode()
    base.negatives(exe)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        test({p:base.read(p) for p in ('files.c','unzip.c','unzip.h')},Path(work),args.asan)


if __name__=='__main__':
    main()
