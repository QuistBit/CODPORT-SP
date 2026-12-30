static void make_wave(int headerJunk,int tail,int rate){
    unsigned char *b;int j,n=13,off=44;
    if(headerJunk)off+=8+headerJunk+(headerJunk&1);
    free(custom.data);memset(&custom,0,sizeof(custom));
    custom.name="sound/ambient/fixture.wav";custom.frames=n;custom.rate=rate;
    custom.channels=2;custom.width=2;custom.offset=off;custom.tail=tail?12:0;
    custom.length=off+4*n+custom.tail;
    b=custom.data=calloc(1,custom.length);assert(b);
    memcpy(b,media[3].data,36);CodMP3_U32(b+4,custom.length-8);
    CodMP3_U32(b+24,rate);CodMP3_U32(b+28,4*rate);
    if(headerJunk){memcpy(b+36,"JUNK",4);CodMP3_U32(b+40,headerJunk);memset(b+44,0x6A,headerJunk);}
    memcpy(b+off-8,"data",4);CodMP3_U32(b+off-4,4*n);
    for(j=0;j<4*n;++j)b[off+j]=(unsigned char)(j*5+13);
    if(tail){memcpy(b+off+4*n,"LIST",4);CodMP3_U32(b+off+4*n+4,3);memcpy(b+off+4*n+8,"end",3);}
}
static int bad;
static void invalid(void){
    int f=streamingSounds[slot()].file,old=opened;
    assert(!play("broken",&custom,0));++bad;
    assert(opened==old+1&&opened-closed==1&&numStreamingSounds==1);
    assert(streamingSounds[slot()].file==f&&handles[f].started);
}
static void synthetic(void){
    int i,j,n,k,s,old,at;unsigned char *b;
    unsigned rates[]={8000,44100,192000};
    for(i=0;i<3;++i){
        make_wave(i==0?0:i==1?3:70001,i!=0,rates[i]);
        dma.speed=rates[i];reset();
        assert(play("fixture",&custom,0));s=slot();
        assert(streamingSounds[s].info.dataofs==custom.offset);
        for(j=0;j<4;++j){
            int f=streamingSounds[s].file;
            const short *p=(const short*)(custom.data+custom.offset);
            old=s_soundtime;S_UpdateStreamingSounds();
            assert(s_rawend[s]==old+13&&handles[f].started&&handles[f].pos==custom.offset);
            for(n=0;n<13;++n){
                portable_samplepair_t o=s_rawsamples[s][(old+n)&(MAX_RAW_SAMPLES-1)];
                assert(o.left==p[2*n]*256&&o.right==p[2*n+1]*256);
            }
            s_soundtime+=13;
        }
        reset();
    }
    dma.speed=44100;reset();assert(play("keep",media+3,0));
    for(k=0;k<23;++k){
        make_wave(9,1,44100);b=custom.data;at=custom.offset;
        switch(k){
        case 0:b[0]^=1;break;
        case 1:b[8]^=1;break;
        case 2:b[4]-=12;break;
        case 3:CodMP3_U32(b+4,custom.length-7);break;
        case 4:b[12]='x';break;
        case 5:CodMP3_U32(b+16,15);break;
        case 6:b[20]=3;break;
        case 7:b[22]=3;break;
        case 8:CodMP3_U32(b+24,0);CodMP3_U32(b+28,0);break;
        case 9:b[28]^=1;break;
        case 10:b[32]^=1;break;
        case 11:b[34]=24;break;
        case 12:CodMP3_U32(b+40,0xffffffff);break;
        case 13:memcpy(b+at-8,"JUNK",4);break;
        case 14:CodMP3_U32(b+at-4,0);break;
        case 15:CodMP3_U32(b+at-4,51);break;
        case 16:CodMP3_U32(b+at-4,10000);break;
        case 17:memcpy(b+at+52,"data",4);break;
        case 18:memcpy(b+at+52,"fmt ",4);break;
        case 19:CodMP3_U32(b+at+56,5);break;
        case 20:custom.length--;CodMP3_U32(b+4,custom.length-8);break;
        case 21:custom.length=44;break;
        case 22:custom.length=COD_MP3_MAX_PCM+1;break;
        }
        invalid();
    }
    reset();printf("synthetic offsets=44,56,70054 high_rate=192000 repeats=12 bad=%d kept=23\n",bad);
}
static void lifetime(void){
    int s,f,n,other;cod1AmbientPlayback r;
    dma.speed=44100;reset();
    make_wave(70001,1,44100);assert(play("first",&custom,0));
    s=slot();f=streamingSounds[s].file;n=opened;
    assert(play("first",&custom,0)&&opened==n&&slot()==s);
    r=event("same",&custom,0);r.plan.gain=1;
    assert(S_Cod1ScriptAmbient(&r)&&opened==n&&!S_Cod1ScriptAmbient(&r));
    assert(streamingSounds[s].file==f&&SCA_Gain(SCA_Relative(s))==0.8f);
    r=event("intent",&custom,0);memset(r.alias,0,sizeof(r.alias));memset(&r.plan,0,sizeof(r.plan));
    r.kind=COD1_AMBIENT_STOP;assert(S_Cod1ScriptAmbient(&r)&&streamingSounds[s].file==f);
    assert(play("second",media+3,100));other=slot();
    assert(s!=other&&numStreamingSounds==2&&SCA_Owns(s)&&SCA_Owns(other));
    s_soundtime+=2205;S_UpdateStreamingSounds();
    assert(numStreamingSounds==2&&s_rawVolume[s].left==102&&s_rawVolume[other].right==51);
    s_soundtime+=2206;S_UpdateStreamingSounds();
    assert(numStreamingSounds==1&&!streamingSounds[s].file&&slot()==other);
    assert(play("third",media+2,0)&&slot()==s&&!streamingSounds[other].file&&numStreamingSounds==1);
    r=event("old_scene",&custom,0);reset();assert(!S_Cod1ScriptAmbient(&r));clean();
    r=event("short",&custom,0);r.plan.looping=0;assert(S_Cod1ScriptAmbient(&r));s=slot();
    S_UpdateStreamingSounds();assert(streamingSounds[s].kill==1);
    S_UpdateStreamingSounds();assert(SCA_Owns(s)&&!streamingSounds[s].file&&numStreamingSounds==0);
    s_soundtime+=13;S_UpdateStreamingSounds();assert(!SCA_Owns(s));reset();
    for(n=1;n<MAX_STREAMING_SOUNDS-1;++n)streamingSounds[n].file=42;
    assert(!play("full",&custom,0)&&!s_cod1Ambient.acquired);
    for(n=1;n<MAX_STREAMING_SOUNDS-1;++n){assert(streamingSounds[n].file==42);streamingSounds[n].file=0;}
    reset();printf("lifetime alias_reuse=1 file_reuse=1 stale=2 stop_noop=1 crossfade=1 replace=1 drain=1 reserved=1\n");
}
static void callbacks(void){
    int i,j,n,k,s,maxRead,maxSeek,attempts=0,consumed=0;
    int prepare[]={OPEN,READ,SEEK,BEGIN,LOCK,UNLOCK};
    int loop[]={STREAM,END,SEEK,READ,BEGIN};
    dma.speed=44100;make_wave(70001,1,44100);
    reset();i=reads;j=seeks;assert(play("probe",&custom,0));
    maxRead=reads-i;maxSeek=seeks-j;assert(maxRead>20&&maxSeek==2);reset();
    for(i=0;i<6;++i){
        int what=prepare[i];
        n=what==READ?maxRead:what==SEEK?maxSeek:1;
        for(k=1;k<=n;++k){
            reset();arm(what,RESET,k);
            assert(!play("reset",&custom,0));caught();clean();++attempts;
        }
    }
    for(i=READ;i<=SEEK;++i){
        n=i==READ?maxRead:maxSeek;
        for(k=1;k<=n;++k){
            reset();assert(play("keep",media+3,0));s=slot();j=streamingSounds[s].file;
            arm(i,SHORT,k);assert(!play("new",&custom,0));caught();++attempts;
            assert(numStreamingSounds==1&&handles[j].started&&streamingSounds[slot()].file==j);
            reset();
        }
    }
    for(i=0;i<5;++i){
        int what=loop[i];n=what==READ?9:1;
        for(k=1;k<=n;++k){
            int op,max=(what==READ||what==SEEK||what==STREAM)?SHORT:DRIFT;
            for(op=RESET;op<=max;++op){
                reset();assert(play("loop",&custom,0));s=slot();j=streamed;
                arm(what,op,k);S_UpdateStreamingSounds();caught();++attempts;
                if(op==RESET){clean();continue;}
                assert(streamed==j+1);
                S_UpdateStreamingSounds();assert(!streamingSounds[s].file&&numStreamingSounds==0);
                assert(streamed==j+1);++consumed;
                reset();
            }
        }
    }
    reset();assert(play("old",&custom,0));arm(CLOSE,RESET,1);
    assert(!play("replacement",media+3,0));caught();++attempts;
    clean();reset();
    printf("callbacks checks=%d prepare_reads=%d prepare_seeks=%d retired=%d\n",attempts,maxRead,maxSeek,consumed);
}
