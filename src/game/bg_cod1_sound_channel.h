#ifndef BG_COD1_SOUND_CHANNEL_H
#define BG_COD1_SOUND_CHANNEL_H
/* Original ENGINE42B6E0/56DA1C alias channel ordinal. These values are NOT
 * RTCW CHAN_* or the six-value script-sound wire adapter. No admission or
 * entity/resource authority is inferred from a valid channel. */
enum { C1SC_AUTO=0,C1SC_MENU=1,C1SC_WEAPON=2,C1SC_VOICE=3,C1SC_ITEM=4,
       C1SC_BODY=5,C1SC_LOCAL=6,C1SC_MUSIC=7,C1SC_ANNOUNCER=8,
       C1SC_SHELLSHOCK=9,C1SC_COUNT=10 };
static int C1SC_Valid(unsigned value){return value<C1SC_COUNT;}
static int C1SC_Spatial(unsigned value){return C1SC_Valid(value) && value!=C1SC_MENU && value<C1SC_BODY;}
static int C1SC_Index(const char *text){
    static const char *names[C1SC_COUNT]={"auto","menu","weapon","voice","item","body","local","music","announcer","shellshock"};
    unsigned i;if(!text || !*text)return -1;
    for(i=0;i<C1SC_COUNT;i++){
        const char *a=text,*b=names[i];unsigned x,y;
        do{x=(unsigned char)*a++;y=(unsigned char)*b++;if(x>='A'&&x<='Z')x+=32;if(y>='A'&&y<='Z')y+=32;if(x!=y)break;}while(x);
        if(!x && !y)return (int)i;
    }return -1;
}
#endif
