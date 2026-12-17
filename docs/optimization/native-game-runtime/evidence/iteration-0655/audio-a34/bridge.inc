static void A34State(unsigned*x,const c1atl14Node_t*n){
 x[0]=A27Word(&n->phase);x[1]=n->cycle;x[2]=A27Word(&n->currentWeight);
 x[3]=A27Word(&n->goalWeight);x[4]=A27Word(&n->oldPhase);x[5]=n->oldCycle;
}
static void A34Boundary(const C1GARecord*r,unsigned end){
 unsigned i,*x,n,s,depth;
 C1ActorXAnimView view;
 if(!a34.open)return;
 for(i=0;i<2;i++){
  x=a34.rows[a34.open-1+i];n=x[2];
  if(!r||!r->used||!r->nodes||!n||n>=C1GA_COUNT||
     x[3]!=r->lease.entity.slot||x[4]!=r->lease.entity.generation){a34.bad=1;continue;}
  if(!end){
   s=n;depth=0;
   while(s<C1GA_COUNT&&s&&(!cod1GenericDefinitions[s].children||!(cod1GenericDefinitions[s].flags&4))&&depth++<C1GA_COUNT)s=cod1GenericDefinitions[s].parent;
   if(s>=C1GA_COUNT||depth>=C1GA_COUNT){a34.bad=1;continue;}
   x[10]=s;x[11]=!!cod1GenericDefinitions[n].children;
  }
  x[69]|=1u<<end;
  A34State(x+40+6*end,r->nodes+n);
  if(ActorXAnimClosureView(r,NULL,&view)){
   const c1XAnimRow_t*row=ActorXAnimViewRow(&view,n);
   x[52+5*end]=1;
   if(row){A29Pair(x+53+5*end,row->generation);x[62+2*end]=row->slot;}
   if(x[10]&&(row=ActorXAnimViewRow(&view,x[10]))!=NULL){
    A29Pair(x+55+5*end,row->generation);x[63+2*end]=row->slot;
   }
  }
 }
}
static void A34Set(const C1GARecord*r,unsigned i,unsigned n,unsigned end){
 unsigned*x;
 if(!a34.open)return;
 x=a34.rows[a34.open-1+i];
 if(x[2]!=n||!n||n>=C1GA_COUNT||x[15]!=end||!(x[69]&1)){a34.bad=1;return;}
 x[15]++;
 A34State(x+16+6*end,r->nodes+n);
 if(x[10])A34State(x+28+6*end,r->nodes+x[10]);
 a34.which=end?0:a34.open+i;
}
