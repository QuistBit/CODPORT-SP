/* Capture simulation state while the original allocation is still held.
 * Model attachment and terrain evaluation follow the ownership change.
 * An unrepresented structural parent is never treated as a free body. */
static int BodyPoseUnattached(const GscEntityRef*ref){
 const C1EntityLink*link=cod1EntityLinks+ref->slot;
 const gentity_t*e=g_entities+ref->slot;
 return !cod1EntityLinkBusy&&!link->owner.epoch&&!link->parent.epoch&&!e->tagParent&&!e->tagName;
}
static int BodyPoseCapture(const cod1ActorRecord_t*a,int now,C1BodyPose*p){
 c1apr14State_t s;
 if(a->scriptedAux.actorSerial!=a->serial||!a->scriptedAux.revision||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||!BodyPoseUnattached(&a->owner))return 0;
 ActorProneRead(a,&s);
 if(now<0||now>INT32_MAX-500||s.start<0||s.start>now||s.duration==INT32_MIN||
    (int64_t)s.start+s.duration>INT32_MAX||(int64_t)s.start-s.duration>INT32_MAX||
    !(s.height>=-1048576&&s.height<=1048576&&s.bodyPitch>=-360&&s.bodyPitch<=360&&
      s.feetPitch>=-360&&s.feetPitch<=360))return 0;
 memset(p,0,sizeof(*p));
 p->support=!C1APR14_Active(&s,now)&&a->defaults.allocation.cell025c!=8;
 memcpy(p->cells,&s.disabled,sizeof(p->cells));
 p->tick=now;p->phase=C1BODY_POSE_CAPTURED;
 return 1;
}
