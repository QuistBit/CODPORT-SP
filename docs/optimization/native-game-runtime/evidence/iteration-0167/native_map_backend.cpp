#include "map_handoff_backend.inc"
extern "C" void MapEalReentry(void);
static EaxFn mapEax;
static ALenum AL_APIENTRY mapEalSet(const GUID*g,ALuint p,ALuint s,ALvoid*v,ALuint n){
 ALenum result=mapEax(g,p,s,v,n);if(!std::memcmp(g,&listenerGuid,sizeof(*g))){eaxSet=mapEax;MapEalReentry();}return result;
}
extern "C" void MapEalFault(void){mapEax=eaxSet;eaxSet=mapEalSet;}
extern "C" int MapDefaultEal(void**out){
 std::vector<unsigned char>b(12);std::memcpy(b.data(),"RIFF",4);std::memcpy(b.data()+8,"eal ",4);
 auto add=[&](const char*tag,const void*p,size_t n){auto at=b.size();b.resize(at+8+n+(n&1));std::memcpy(b.data()+at,tag,4);uint32_t len=static_cast<uint32_t>(n);std::memcpy(b.data()+at+4,&len,4);std::memcpy(b.data()+at+8,p,n);};
 add("denv",&quietEnv,sizeof(quietEnv));unsigned char env[16]{};std::memcpy(env,"envpnum ",8);uint32_t four=4;std::memcpy(env+8,&four,4);add("LIST",env,sizeof(env));
 unsigned char geometry[40]{};std::memcpy(geometry,"gempgema",8);uint32_t size=28,none=0xffffffffu;std::memcpy(geometry+8,&size,4);std::memcpy(geometry+20,&none,4);add("LIST",geometry,sizeof(geometry));
 uint32_t length=static_cast<uint32_t>(b.size()-8);std::memcpy(b.data()+4,&length,4);*out=std::malloc(b.size());assert(*out);std::memcpy(*out,b.data(),b.size());return static_cast<int>(b.size());
}
