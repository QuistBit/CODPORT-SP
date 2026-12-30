"""Round-trip sound packets through the actual engine command tokenizer."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_voice_packet.h"
#define MAX_STRING_TOKENS 128
static int cmd_argc;
static const char*cmd_argv[MAX_STRING_TOKENS];
static char cmd_tokenized[2048];
/* tokenizer */
static void check(const char *file){
 char b[C1V_CAPACITY],limited[C1V_CAPACITY];
 C1VPacket p={0},q={0};
 C1NPacket n={0};Cod1SoundPacket s={0},*sound=&p.sound.sound;
 cod1VoiceRequest req={0};
 size_t len;
 sound->epoch=71;sound->sequence=32;sound->entity=178;sound->channel=3;
 sound->gain=.75f;sound->pitch=1;sound->dist_min=50;sound->dist_max=300;
 sound->origin[0]=-500.25f;sound->origin[2]=21.f;
 p.sound.session=13;p.sound.generation=1;
 assert(Cod1SS_Path(file,sound->path));
 assert(C1S_Encode(b,sizeof(b),sound));
 if(!strcmp(file,"voice/standard.wav")){
  assert(!strcmp(b,"c1s 1 0000000000000047 0000000000000020 sound/voice/standard.wav"
   " 000000b2 00000003 c3fa2000 00000000 41a80000 3f400000 3f800000 42480000 43960000"));
 }
 len=strlen(b);
 assert((b[40]=='"')==(strchr(file,' ')!=NULL));
 assert(len==40+strlen(sound->path)+9*9+(strchr(file,' ')?2:0));
 assert(!C1S_Encode(limited,len,sound)&&C1S_Encode(limited,len+1,sound)&&!strcmp(b,limited));
 Cmd_TokenizeString(b);
 assert(cmd_argc==C1S_ARGC&&!strcmp(cmd_argv[4],sound->path));
 assert(C1S_Decode(cmd_argc,cmd_argv,&s)&&!memcmp(&s,sound,sizeof(s)));
 assert(C1N_EncodePacket(b,sizeof(b),&p.sound));
 Cmd_TokenizeString(b);
 assert(cmd_argc==C1N_ARGC&&!strcmp(cmd_argv[4],sound->path));
 assert(C1N_DecodePacket(cmd_argc,cmd_argv,&n)&&!memcmp(&n,&p.sound,sizeof(n)));
 assert(C1V_EncodePacket(b,sizeof(b),&p));
 Cmd_TokenizeString(b);
 assert(cmd_argc==C1V_ARGC&&!strcmp(cmd_argv[4],sound->path));
 assert(C1V_DecodePacket(cmd_argc,cmd_argv,&q)&&!memcmp(&q,&p,sizeof(p)));
 req.operation=C1V_STREAM_PLAY;req.incarnation=1;req.packet=q.sound;
 assert(C1V_RequestValid(&req));
 /* Dense SP maps can spawn a voice owner above the legacy 10-bit range. */
 sound->entity=1242;
#ifdef CAPTURED_118C
 /* The historical validator is the regression control. The live recipe
  * must select the shared headers instead, including inside this group. */
 assert(!C1V_EncodePacket(b,sizeof(b),&p));
#else
 assert(C1V_EncodePacket(b,sizeof(b),&p));Cmd_TokenizeString(b);
 assert(C1V_DecodePacket(cmd_argc,cmd_argv,&q)&&q.sound.sound.entity==1242);
 req.packet=q.sound;assert(C1V_RequestValid(&req));
#endif
 req.packet.sound.entity=COD1_ENTITY_SLOTS;
 assert(!C1V_RequestValid(&req));
 sound->entity=COD1_ENTITY_SLOTS;assert(!C1V_EncodePacket(b,sizeof(b),&p));
}
int main(void){
 static const char *bad[]={"dir name/take.wav","dir/ take.wav","take .wav","take  two.wav",
 "dir/../take.wav","take\ttwo.wav","take\"two.wav","take;two.wav","dir//take.wav","take two.ogg"};
 char path[COD1_SS_PATH_BYTES],longest[COD1_SS_PATH_BYTES]={0};unsigned i;
 for(i=0;i<sizeof(bad)/sizeof(*bad);i++)assert(!Cod1SS_Path(bad[i],path));
 check("voice/standard.wav");
 check("voice/alternate take.wav");
 check("voice/alternate take 2.WAV");
 memset(longest,'a',sizeof(longest)-11);longest[200]=' ';
 strcpy(longest+sizeof(longest)-11,".wav");
 check(longest);
 printf("PASS sound, notify and voice packets, argc %d/%d/%d\n",C1S_ARGC,C1N_ARGC,C1V_ARGC);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    cmd = (ROOT / "src/qcommon/cmd.c").read_text(encoding="latin1")
    start = cmd.index("void Cmd_TokenizeString( const char *text_in ) {")
    code = CHECK.replace("/* tokenizer */", cmd[start:cmd.index("\n}", start) + 2])
    profiles = json.loads((ROOT / "tools/windows-headers.json").read_text(encoding="utf-8"))
    flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
    for lane in ["campaign", "118C", "training"]:
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for name in ("script_sound", "script_sound_packet", "sound_notify", "sound_notify_packet",
                         "voice_stream", "voice_packet", "script_quake"):
                header = "bg_cod1_" + name + ".h"
                src = GAME / header
                if lane == "campaign" and (CAMPAIGN / header).is_file():
                    src = CAMPAIGN / header
                if lane == "118C":
                    key = "src/game/" + header
                    src = ROOT / profiles[lane].get(key, key)
                (folder / header).write_bytes(src.read_bytes())
            preamble = "#define CAPTURED_118C 1\n" if lane == "118C" else ""
            (folder / "test.c").write_text(preamble + code, encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            "/I" + str(GAME), "test.c", "/link", "/incremental:no"],
                           check=True, cwd=folder)
            subprocess.run([folder / "test.exe"], check=True, cwd=folder)


if __name__ == "__main__":
    main()
