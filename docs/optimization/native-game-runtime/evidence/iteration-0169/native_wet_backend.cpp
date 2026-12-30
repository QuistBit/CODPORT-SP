#include "../iteration-0168/native_spatial_backend.cpp"
extern "C" void NativeWetCallback(int);
static EaxFn wetSet;
static int wetFault;
static ALenum AL_APIENTRY wetSetter(const GUID*g,ALuint p,ALuint s,ALvoid*v,ALuint n){
 auto original=wetSet;int mode=wetFault;
 if(!std::memcmp(g,&sourceGuid,sizeof(*g))&&mode){wetFault=0;eaxSet=original;if(mode==4)return AL_INVALID_VALUE;auto result=original(g,p,s,v,n);NativeWetCallback(mode);return result;}
 return original(g,p,s,v,n);
}
extern "C" void NativeWetInject(int mode){wetSet=eaxSet;wetFault=mode;eaxSet=wetSetter;}
extern "C" void NativeWetAssert(int slot,int obstruction,int occlusion,int room){
 EAXSourceProperties value{};auto &voice=nativeVoices[slot].voice;
 assert(voice.source&&voice.props&&!eaxGet(&sourceGuid,1,voice.source,&value,sizeof(value)));
 assert(value.lObstruction==obstruction&&value.lOcclusion==occlusion&&value.lRoom==room);
 assert(!std::memcmp(&voice.acoustic,&value,sizeof(value)));
 if(obstruction)assert(value.flObstructionLFRatio==.2f);
 if(occlusion)assert(value.flOcclusionLFRatio==.2f&&value.flOcclusionRoomRatio==.6f);
}
/* Authored valid two-leaf EAL. Real parser/BSP/listener/source/matrix/EAX
 * consumers execute; no original map geometry or materials are embedded. */
extern "C" int NativeWetDataset(void**out,int occlusion){
 using Bytes=std::vector<unsigned char>;Bytes b(12);std::memcpy(b.data(),"RIFF",4);std::memcpy(b.data()+8,"eal ",4);
 auto raw=[](Bytes&v,const void*p,size_t n){auto at=v.size();v.resize(at+n);std::memcpy(v.data()+at,p,n);};
 auto chunk=[&](Bytes&v,const char*tag,const void*p,size_t n){raw(v,tag,4);uint32_t count=static_cast<uint32_t>(n);raw(v,&count,4);raw(v,p,n);if(n&1)v.push_back(0);};
 EAXDiffractionModel diffraction{};ListenerAttributes listenerDefaults{};SourceAttributes sourceDefaults{};
 MaterialAttributes obstacle{-2300,.2f,.6f,occlusion?EMMATERIAL_OCCLUDES:EMMATERIAL_OBSTRUCTS};
 chunk(b,"gdfm",&diffraction,sizeof(diffraction));chunk(b,"lisa",&listenerDefaults,sizeof(listenerDefaults));chunk(b,"denv",&quietEnv,sizeof(quietEnv));chunk(b,"dsrc",&sourceDefaults,sizeof(sourceDefaults));chunk(b,"dmat",&obstacle,sizeof(obstacle));
 uint32_t one=1;char name[32]="authored-native-source",file[260]{};
 Bytes env;raw(env,"envp",4);chunk(env,"num ",&one,4);chunk(env,"nams",name,sizeof(name));chunk(env,"lisp",&quietEnv,sizeof(quietEnv));chunk(b,"LIST",env.data(),env.size());
 Bytes geometry;raw(geometry,"gemp",4);chunk(geometry,"num ",&one,4);chunk(geometry,"nams",name,sizeof(name));chunk(geometry,"fils",file,sizeof(file));
 Bytes data;uint32_t header[]={0,1,0,1,2};raw(data,header,sizeof(header));int id=0;raw(data,&id,4);raw(data,&id,4);
 int matrix[]={-2,-1,-1,-2};raw(data,matrix,sizeof(matrix));SplitNode split{};split.normal.fY=1;split.childFront=LeafMask|1;split.childBack=LeafMask;raw(data,&split,sizeof(split));Zone zones[2]={{0,-1},{0,0}};raw(data,zones,sizeof(zones));uint32_t zero=0;raw(data,&zero,4);chunk(geometry,"gema",data.data(),data.size());chunk(b,"LIST",geometry.data(),geometry.size());
 uint32_t size=static_cast<uint32_t>(b.size()-8);std::memcpy(b.data()+4,&size,4);*out=std::malloc(b.size());assert(*out);std::memcpy(*out,b.data(),b.size());return static_cast<int>(b.size());
}
