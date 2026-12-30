"""Exercise active SP snapshots through the local packet ring and real fragments."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from run_actor_eye_query_test import function
from run_campaign_server_queue_test import active, stage, STARTUP, source as queue_source


DRIVER = r"""
static client_t clients[2];
static int packetBytes,sends,parts,begins,stamp,refuse,rateCalls,signatures;
static byte payload[MAX_MSGLEN];
static cvar_t off;
const char *NET_AdrToString(netadr_t a) { return "loopback"; }
void NET_SendPacket(netsrc_t sock,int length,const void *data,netadr_t to) {
    assert(sock==NS_SERVER && length<=MAX_PACKETLEN);
    ++parts;
    if(to.type==NA_LOOPBACK){
        assert(NET_LocalServerPacketSlots()>0);
        NET_SendLoopPacket(sock,length,data,to);
    }
}
@CHANNEL@
static int SV_RateMsec(client_t*c,int bytes) {
    ++rateCalls;
    assert(bytes>=0);
    return 40;
}
static qboolean SV_TrySendClientSnapshot(client_t*c) {
    assert(!c->netchan.unsentFragments);
    ++sends;
    if(refuse)return qfalse;
    c->frames[c->netchan.outgoingSequence & PACKET_MASK].ps.commandTime=1000+17*sends;
    Netchan_Transmit(&c->netchan,packetBytes,payload);
    c->nextSnapshotTime=svs.time-1;
    return qtrue;
}
void SV_LocalClockSigned(int message,int commandTime) {
    ++signatures;
    assert(message==signatures && commandTime==1000+17*message);
}
void SV_C1SP_Begin(int message,int now,const clientSnapshot_t*f) {
    assert(now==svs.time && f==&clients[0].frames[message&PACKET_MASK]);
    ++begins;stamp=message;
}
@SEND@
static void start(int kind,int index,int state){
    client_t *c=clients+index;
    memset(clients,0,sizeof(clients));memset(loopbacks,0,sizeof(loopbacks));
    maxcv.integer=2;svs.clients=clients;svs.time=500;
    showpackets=showdrop=qport=&off;
    c->state=state;c->netchan.sock=NS_SERVER;c->netchan.remoteAddress.type=kind;
    c->netchan.outgoingSequence=1;
    sends=parts=begins=stamp=rateCalls=refuse=signatures=0;
}
static int deliver(int padding,int length,int capture){
    static netchan_t receiver;
    static byte bytes[MAX_MSGLEN];
    int full=0,steps=0,packets=0,prior=0;
    netadr_t from;
    msg_t m;
    memset(&receiver,0,sizeof(receiver));receiver.sock=NS_CLIENT;
    receiver.remoteAddress.type=NA_LOOPBACK;
    start(NA_LOOPBACK,0,CS_ACTIVE);
    packetBytes=length;
    for(int i=0;i<padding;i++){
        int signature=10000+i;
        NET_SendLoopPacket(NS_SERVER,sizeof(signature),&signature,receiver.remoteAddress);
    }
    assert(NET_LocalServerPacketSlots()==MAX_LOOPBACK-padding);
    for(int i=0;i<packetBytes;i++)payload[i]=(byte)(i*29+length);
    while(!full){
        int next=sends==0 && NET_LocalServerPacketSlots()>0;
        assert(steps++<4);
        assert(SV_SendClientMessagesForPublish(capture)==next);
        assert(!rateCalls && sends<=1 && begins==(sends&&capture) && signatures==sends);
        if(begins)assert(stamp==1);
        assert(loopbacks[NS_CLIENT].send-loopbacks[NS_CLIENT].get<=MAX_LOOPBACK);
        if(clients[0].netchan.unsentFragments)assert(!NET_LocalServerPacketSlots());
        MSG_Init(&m,bytes,sizeof(bytes));
        while(NET_GetLoopPacket(NS_CLIENT,&from,&m)){
            if(prior<padding){
                int signature;
                assert(m.cursize==sizeof(signature));memcpy(&signature,m.data,sizeof(signature));
                assert(signature==10000+prior++);
                continue;
            }
            assert(!full);packets++;
            if(Netchan_Process(&receiver,&m)){
                assert(m.cursize==length+4 && !memcmp(m.data+4,payload,length));
                assert(receiver.incomingSequence==1 && !receiver.dropped);
                ++full;
            }else{
                assert(!receiver.incomingSequence && !receiver.dropped);
            }
        }
        svs.time+=50;
    }
    assert(prior==padding && sends==1 && begins==capture && packets==parts);
    assert(packets==length/FRAGMENT_SIZE+1);
    assert(!clients[0].netchan.unsentFragments && clients[0].netchan.outgoingSequence==2);
    assert(steps==(packets+padding+MAX_LOOPBACK-1)/MAX_LOOPBACK);
    return steps;
}
/* Repeated active frames with real server command admission, message
 * compression, fragment reassembly and client command selection. The
 * opaque snapshot body is synthetic. ACK only after reading the EOF. */
static void stream(void){
    static netchan_t receiver;
    static byte bytes[MAX_MSGLEN];
    static char commands[13][227];
    client_t *c=clients;
    netadr_t from;
    int count=0;
    msg_t m;
    setup();
    {
        client_t *initial=svs.clients;
        start(NA_LOOPBACK,0,CS_ACTIVE);
        c->reliableCommands=initial->reliableCommands;
    }
    receiver.sock=NS_CLIENT;
    receiver.remoteAddress.type=NA_LOOPBACK;
    for(int step=1;step<=160;step++){
        int complete=0,base=c->reliableSequence;
        for(int i=0;i<13;i++){
            int pos=sprintf(commands[i],"c1t %d ",base+i+1);
            for(;pos<226;pos++)commands[i][pos]='0'+(pos+step+i)%10;
            commands[i][226]=0;
            assert(SV_Cod1TrySendServerCommand(0,commands[i]));
        }
        MSG_Init(&m,payload,sizeof(payload));
        MSG_WriteLong(&m,step);
        SV_UpdateServerCommandsToClient(c,&m);
        MSG_WriteByte(&m,svc_snapshot);
        for(int j=0;j<1865;j++)MSG_WriteByte(&m,(j+step)&255);
        MSG_WriteByte(&m,svc_EOF);
        assert(!m.overflowed&&m.cursize>FRAGMENT_SIZE*2);
        packetBytes=m.cursize;
        assert(SV_SendClientMessagesForPublish(qtrue)&&begins==step&&stamp==step);
        assert(sends==step&&signatures==step&&!c->netchan.unsentFragments);
        MSG_Init(&m,bytes,sizeof(bytes));
        while(NET_GetLoopPacket(NS_CLIENT,&from,&m)){
            assert(!complete);
            if(!Netchan_Process(&receiver,&m))continue;
            ++complete;
            assert(receiver.incomingSequence==step&&!receiver.dropped);
            MSG_Bitstream(&m);
            assert(MSG_ReadLong(&m)==step);
            for(int i=0;i<13;i++){
                assert(MSG_ReadByte(&m)==svc_serverCommand);
                CL_ParseCommandString(&m);
                wanted=commands[i];
                assert(CL_GetServerCommand(++count));
                assert(clc.lastExecutedServerCommand==count);
            }
            assert(MSG_ReadByte(&m)==svc_snapshot);
            for(int j=0;j<1865;j++)assert(MSG_ReadByte(&m)==((j+step)&255));
            assert(MSG_ReadByte(&m)==svc_EOF);
            assert(count==c->reliableSequence);
            c->reliableAcknowledge=count;
            SV_FreeAcknowledgedReliableCommands(c);
        }
        assert(complete==1&&NET_LocalServerPacketSlots()==MAX_LOOPBACK);
        svs.time+=200;
    }
    printf("PASS %d reliable commands over %d consecutive fragmented local snapshots\n",count,sends);
}
static void pacing(int kind,int index,int state){
    qboolean initial;
    client_t *c=clients+index;
    start(kind,index,state);
    packetBytes=FRAGMENT_SIZE*4;
    initial=SV_SendClientMessagesForPublish(qtrue);
    assert(!initial && parts==1 && sends==1 && !begins && c->netchan.unsentFragments);
    assert(!SV_SendClientMessagesForPublish(qtrue));
    assert(parts==2 && rateCalls==1 && c->nextSnapshotTime==svs.time+40);
    assert(!SV_SendClientMessagesForPublish(qtrue) && parts==2 && !signatures);
}
int main(void){
    int lengths[]={1,1299,1300,1301,2599,2600,2601,9181,15998,19499,19500,
                   20799,20800,20801,21678,32500,32767,32768,32769,33801,64999,65000,65001,MAX_MSGLEN-4};
    int cases=0;
    Swap_Init();
    for(unsigned i=0;i<sizeof(lengths)/sizeof(lengths[0]);i++){
        for(int p=0;p<=MAX_LOOPBACK;p++)for(int capture=0;capture<2;capture++){
            deliver(p,lengths[i],capture);++cases;
        }
    }
    assert(deliver(0,21678,1)==1);
    assert(deliver(0,MAX_MSGLEN-4,1)==1);
    assert(deliver(0,9181,1)==1);
    pacing(NA_LOOPBACK,0,CS_PRIMED);
    pacing(NA_LOOPBACK,1,CS_ACTIVE);
    pacing(NA_IP,0,CS_ACTIVE);
    start(NA_LOOPBACK,0,CS_ACTIVE);
    clients[0].nextSnapshotTime=svs.time+1;
    assert(!SV_SendClientMessagesForPublish(qtrue)&&!parts&&!sends&&!begins);
    ++svs.time;refuse=1;
    assert(!SV_SendClientMessagesForPublish(qtrue)&&!parts&&sends==1&&!begins&&!signatures);
    stream();
    printf("PASS %d loopback messages, partial and full rings, exact fragment boundaries, single pose, unchanged pacing\n",cases);
    return 0;
}
"""


def source():
    net = active(Path("src/qcommon/net_chan.c")).read_text("latin1")
    sv = active(Path("src/server/sv_snapshot.c")).read_text("latin1")
    wrapper = active(Path("src/server/sv_net_chan.c")).read_text("latin1")
    prefix = queue_source().split(STARTUP, 1)[0]
    limits = net[net.index("#define MAX_PACKETLEN"):net.index("/*", net.index("static char *netsrcString"))]
    ring = net[net.index("#define MAX_LOOPBACK"):net.index("qboolean    NET_GetLoopPacket(")]
    channel = "\n".join(function(net, name) for name in (
        "void Netchan_TransmitNextFragment(", "void Netchan_Transmit(", "qboolean Netchan_Process("))
    send = "\n".join((function(wrapper, "void SV_Netchan_TransmitNextFragment("),
                      function(sv, "static void SV_SendLocalFragments("),
                      function(sv, "qboolean SV_SendClientMessagesForPublish(")))
    return "\n".join((prefix, limits, ring, function(net, "qboolean    NET_GetLoopPacket("),
                      function(net, "void NET_SendLoopPacket("),
                      DRIVER.replace("@CHANNEL@", channel).replace("@SEND@", send)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    cc = Path(shutil.which("cl.exe"))
    with tempfile.TemporaryDirectory(prefix="local_snapshot_") as name:
        work = Path(name)
        stage(work)
        (work / "test.c").write_bytes(source().encode("latin1"))
        if args.asan:
            dll = "clang_rt.asan_dynamic-i386.dll"
            shutil.copyfile(cc.parent / dll, work / dll)
        cmd = [str(cc), "/nologo", "/W3", "/we4013", "/wd4505", "/O2", "/MT", "/Gy",
               "/Oy-", "/fp:strict", "/std:c11", "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS",
               "/Isrc/server", *(["/fsanitize=address", "/Zi"] if args.asan else []),
               "test.c", "src/qcommon/msg.c", "src/qcommon/huffman.c", "src/game/q_shared.c",
               "/Fe:test.exe", "/link", "/OPT:REF", "/stack:8388608"]
        subprocess.run(cmd, check=True, cwd=work, timeout=120)
        subprocess.run([work / "test.exe"], cwd=work, check=True, timeout=120)


if __name__ == "__main__":
    main()
