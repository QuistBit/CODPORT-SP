/* Authored physical-only operand construction for pre-existing backend
 * tests. The complete C pipeline separately computes the original projection.
 * These wrappers never replace the production position/owner consumer. */
static ALabNativePosition PhysicalPosition(const float*p){ALabNativePosition v{};if(p){std::memcpy(v.world,p,12);std::memcpy(v.provider,p,12);}return v;}
static int PhysicalPrepareOneShot(int slot,unsigned long long cookie,unsigned long long resource,const short*pcm,int frames,int rate,const float*p,int relative,int wet,float gain,float pitch,double offset){auto v=PhysicalPosition(p);return ALab_NativePrepareOneShot(slot,cookie,resource,pcm,frames,rate,p?&v:nullptr,relative,wet,gain,pitch,offset);}
static int PhysicalPrepareLoop(int slot,unsigned long long cookie,unsigned long long resource,const short*pcm,int frames,int rate,const float*p,int relative,int wet,float gain,float pitch,double offset){auto v=PhysicalPosition(p);return ALab_NativePrepareLoop(slot,cookie,resource,pcm,frames,rate,p?&v:nullptr,relative,wet,gain,pitch,offset);}
static int PhysicalUpdate(int slot,unsigned long long cookie,unsigned long long resource,const float*p,int relative,int wet,float gain,float pitch){auto v=PhysicalPosition(p);return ALab_NativeUpdate(slot,cookie,resource,p?&v:nullptr,relative,wet,gain,pitch);}
