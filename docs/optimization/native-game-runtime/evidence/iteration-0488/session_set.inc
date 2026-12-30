/* A completed validation pair is not write authority. Claim a separate,
 * exact startup SetAnim at most once while the original invoke owns it.
 * The initial zero bucket is not a partial step or an open frame. */
int MapSessionInitialSet(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx,int take){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 GscR237FrameView v;
 if(!l||l->initialSetTaken||!l->borrowed||l->taken!=2||l->checking||
    q!=&l->q||q->method!=GSC_ACTOR_ANIMATION_SET||current!=session_map_validation_current||
    l->nonce!=(uintptr_t)ctx||(take!=0&&take!=1)||!session_map_actor_animation_scope(l)||
    l->now||!l->s->actor_construct_complete||!l->s->r237_frame_buckets_enabled||
    !gsc_runtime_r237_frame_view(l->r,&v)||v.frame_open||v.frame_generation||
    v.host_now_ms||v.vm_bucket_ms)return 0;
 if(take)l->initialSetTaken=1;
 return 1;
}
