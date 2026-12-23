/* The VM and Session already qualify the namespace identity and the
 * calling frame. GAME requires the exact linked leaf and Runtime again. */
static int GscMapPoseQuery(void*user,const GscStartOriginRequest*input,GscStartOriginReply*out,
    char*error,size_t cap,int(*current)(void*),void*context){
 GscStartOriginRequest request;
 GscStartOriginReply result;
 GscAnimationLengthRequest key={0};
 GscMapClipRead b;
 int ok=0;
 (void)user;
 if(gscMapLengthBusy){gscMapLengthCancelled=1;return 0;}
 if(!current||!GscMapClipOutputs(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;
 request=*input;
 if(!request.catalog_identity||request.now_ms<0||(request.query_kind<1||request.query_kind>3))return 0;
 key.runtime_identity=request.runtime_identity;key.ordinal=request.ordinal;key.flags=request.flags;
 memcpy(key.tree,request.tree,sizeof(key.tree));memcpy(key.name,request.name,sizeof(key.name));
 if(!GscMapClipBegin(&key,&b))return 0;
#define MAP_POSE_CURRENT (GscMapClipCurrent(&b)&&!memcmp(input,&request,sizeof(request)))
 if(!b.row.sampled||!MAP_POSE_CURRENT||current(context)!=1||!MAP_POSE_CURRENT)goto done;
 if(request.query_kind==3){
  if(!b.row.sampledEnd||!C1ASP14_Cycle(request.angles,b.row.start.translation,
                                        b.row.endTranslation,result.vector))goto done;
 }else if(!C1ASP14_Query(request.query_kind,request.origin,request.angles,b.row.start.q2,
                   b.row.start.translation,result.vector))goto done;
 if(current(context)!=1||!MAP_POSE_CURRENT)goto done;
 *out=result;ok=1;
done:
#undef MAP_POSE_CURRENT
 gscMapLengthBusy=0;if(!ok)GscTestError(error,cap,"map start-pose resource or caller retired");return ok;
}
static const GscStartOriginHost gscMapPoseHost={NULL,GscMapPoseQuery};
