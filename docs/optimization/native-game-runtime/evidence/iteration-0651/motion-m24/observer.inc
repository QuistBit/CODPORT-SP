/* Private diagnostic, same DLL as M22Life. Only static observer state is written. */
extern int M22Life(const GscEntityRef*,uint64_t,cod1PlayerLifetime_t*);
typedef struct {uint32_t v[48];} M24Row;
typedef struct {
 M24Row rows[COD1_SENTIENT_CAPACITY];
 unsigned n,player,tick,frame;
} M24Snapshot;
static int M24Capture(const cod1ActorLease_t*l,int popped,M24Snapshot*z){
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 unsigned i,seen=0;
 const cod1ActorRecord_t*self;
 memset(z,0,sizeof(*z));
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR)return 1;
 self=cod1Actors+l->actorIndex;
 if(!G_Cod1ActorReserveSettled()||cod1ControllerOperation.busy||cod1ActorCriticalBusy||
    cod1NormalOperation.busy||cod1NormalUpdate.busy)return 2;
 if(self->critical.top||self->critical.command_count||self->critical.stack[0]!=4||
    self->turretMount.currentTop||self->turretMount.currentStack[0]!=4||
    !self->scriptedController.entered||self->scriptedController.invalid||
    self->scriptedController.actorSerial!=l->serial||
    !!self->scriptedController.resumed4!=popped||
    !!self->scriptedController.selectionSerial!=popped)return 3;
 if(!ActorPerceptionPoolRead(cells))return 4;
 z->tick=level.time;z->frame=level.framenum;
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++)if(cells[i].activation>=0){
  const cod1SentientRecord_t*s=cod1Sentients+i;
  const gentity_t*e;
  cod1ActorLease_t m;
  uint32_t*r=z->rows[z->n++].v;
  if(!ActorPerceptionMemberLease(s,&m))return 5;
  e=g_entities+m.entity.slot;
  r[0]=i;r[1]=m.actorIndex;r[2]=m.entity.slot;r[3]=m.entity.generation;
  r[4]=(uint32_t)m.serial;r[5]=(uint32_t)(m.serial>>32);
  r[6]=cells[i].activation;r[7]=cells[i].team;r[8]=ActorFloatBits(s->defaults.goalradius);
  memcpy(r+10,e->r.currentOrigin,12);memcpy(r+13,e->s.pos.trBase,12);
  r[46]=!!e->r.linked;r[47]=ActorFloatBits(s->defaults.goalradiusSquared);
  if(m.kind==COD1_ACTOR_LEASE_PLAYER){
   cod1PlayerLifetime_t life;
   if(z->player||m.entity.slot)return 6;
   z->player=1;
   if(level.clients&&level.maxclients>=1&&e->client==level.clients&&
      level.clients->pers.connected==CON_CONNECTED&&M22Life(&m.entity,m.serial,&life)){
    memcpy(r+16,level.clients->ps.origin,12);z->player=2;r[9]|=4;
   }
  }else{
   const cod1ActorRecord_t*a=cod1Actors+m.actorIndex;
   const Cod1ObservationTarget*t=&a->avoidance778;
   const uint32_t*b=a->defaults.lifeWords,*p=a->defaults.pathWords;
   GscEntityRef empty={0};cod1ActorLease_t chain;
   unsigned bit=1u<<m.actorIndex;
   if(seen&bit)return 7;
   seen|=bit;
   r[22]=a->defaults.allocation.cell025c;
   r[23]=ActorFloatBits(a->defaults.allocation.interval);
   r[24]=ActorFloatBits(a->defaults.allocation.personalspace);
   r[25]=a->rawGoalCell078f;
   if(a->nativeDataInitialized){
    r[9]|=2;memcpy(r+16,a->nativeData.entity.origin,12);
    memcpy(r+19,a->nativeData.entity.originTrajectory,12);
   }
   if(a->dataInitialized){
    r[9]|=1;memcpy(r+26,b+3,12);memcpy(r+29,b+11,8);
    r[31]=b[60];r[32]=b[6]&65535u;
    if(ActorContactCurrent(r[31],&a->contacts.hit))r[9]|=8;
    if(ActorContactCurrent(r[32],&a->contacts.ground))r[9]|=16;
    r[33]=p[(0x6f8-0x374)/4];r[34]=p[(0x6fc-0x374)/4]>>16;
    r[35]=p[(0x70c-0x374)/4];r[36]=p[(0x710-0x374)/4];r[37]=p[(0x724-0x374)/4];
    r[38]=b[(0x2d0-0x26c)/4];
   }
   if(!t->serial&&ActorRefEqual(&t->owner,&empty))r[9]|=32;
   else if(t->serial&&SentientLeaseForEntity(&t->owner,&chain)&&
      chain.kind==COD1_ACTOR_LEASE_ACTOR&&chain.serial==t->serial&&ActorLeaseValid(&chain)){
    r[9]|=64;r[39]=chain.entity.slot;
   }
   r[40]=a->activation;r[41]=!!a->alive;r[42]=!!a->initialized;
   r[43]=!!a->spatial.linked;r[44]=a->turretMount.currentStack[0];r[45]=a->turretMount.currentTop;
  }
 }
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)
  if((cod1Actors[i].activation>=0)!=!!(seen&(1u<<i)))return 8;
 return 0;
}
static void M24Read(const cod1ActorLease_t*l,int popped){
 static cod1ActorLease_t first;
 static int busy,closed;
 M24Snapshot z,repeat;
 unsigned i,j,hash=2166136261u,k;
 int err;
 if(busy||!l||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR)return;
 if(!popped){
  if(first.entity.epoch==l->entity.epoch||!cod1Actors[l->actorIndex].placedInitAttempted)return;
  for(k=0;k<l->actorIndex;k++)
   if(cod1Actors[k].activation>=0&&cod1Actors[k].placedInitAttempted)return;
  first=*l;closed=0;
 }else{
  if(closed||!ActorRefEqual(&first.entity,&l->entity)||first.serial!=l->serial||
     first.actorIndex!=l->actorIndex||first.sentientIndex!=l->sentientIndex)return;
  closed=1;
 }
 busy=1;
 err=M24Capture(&first,popped,&z);
 if(!err&&(M24Capture(&first,popped,&repeat)||memcmp(&z,&repeat,sizeof(z))))err=9;
 if(err)G_Printf("[M24 X] %d %d\n",popped,err);
 else{
  G_Printf("[M24 H] %d %llu %u %u %u %u %u\n",popped,(unsigned long long)first.entity.epoch,
           z.frame,z.tick,first.sentientIndex,z.player,z.n);
  for(i=0;i<z.n;i++){
   const uint32_t*r=z.rows[i].v;
   for(j=0;j<48;j++)hash=(hash^r[j])*16777619u;
   G_Printf("[M24 R] %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x\n",
      r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],
      r[8],r[9],r[10],r[11],r[12],r[13],r[14],r[15],
      r[16],r[17],r[18],r[19],r[20],r[21],r[22],r[23],
      r[24],r[25],r[26],r[27],r[28],r[29],r[30],r[31],
      r[32],r[33],r[34],r[35],r[36],r[37],r[38],r[39],
      r[40],r[41],r[42],r[43],r[44],r[45],r[46],r[47]);
  }
  G_Printf("[M24 E] %x\n",hash);
 }
 busy=0;
}
