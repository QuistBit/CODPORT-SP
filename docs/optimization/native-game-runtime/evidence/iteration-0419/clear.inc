/* GAME constructor op 99. Only the private ActorFaceFrame stage may enter.
 * No callbacks or publication until the complete constructor commits.
 * Every sibling subtree is disjoint. ClearGoal uses only its own row and
 * the pre-clear active mask. A prepared catalog has parent < child, so
 * ascending source order within each subtree is parent-first and retains
 * the previous order of sparse name removals, including tail bytes. */
static int ActorNormalClearInner(C1GARecord *r,unsigned root){
 const c1agt14Definition_t *d=cod1GenericDefinitions;
 uint16_t first[C1GA_COUNT]={0},next[C1GA_COUNT];
 unsigned char active[C1GA_COUNT];
 unsigned i,p,k;
 if(!C1AGT14_Valid(d,r->nodes,C1GA_COUNT))return 0;
 for(i=C1GA_COUNT-1;i>root;i--){
  p=i;
  while(d[p].parent>root){
   if(d[p].parent>=p)return 0;
   p=d[p].parent;
  }
  if(d[p].parent!=root)continue;
  next[i]=first[p];first[p]=(uint16_t)i;
 }
 C1AGT37_ActivePaths(d,r->nodes,C1GA_COUNT,active);
 for(k=root+1;k<C1GA_COUNT;k++)for(i=first[k];i;i=next[i]){
  c1atl14Node_t *n=r->nodes+i;
  if(!C1AGT49_ClearDormant(n,1,active[i])&&!C1ATL14_ClearGoal(n,.2f,active[i]))return 0;
  ActorGenericNamedCancelCell(r,i);
 }
 return 1;
}
static int ActorNormalClearChildren(C1GARecord *r,unsigned root){
 int ok;
 if(!r||!r->nodes||!r->notify||!r->names||!root||root>=C1GA_COUNT||
    !cod1GenericDefinitions[root].children)return 0;
 if(!ActorCurrentRootPrepared()){
  unsigned i;
  for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==root){
   if(!C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,i,.2f))return 0;
   ActorGenericNamedCancelSubtree(r,i);
  }
  return 1;
 }
#if defined(_MSC_VER) && defined(_M_IX86)
 {
  unsigned char outer[108];uint32_t savedMx,nearestMx=0x1f80;const unsigned short cw=0x027f;
  __asm fnsave outer
  __asm stmxcsr savedMx
  __asm fldcw cw
  __asm ldmxcsr nearestMx
  ok=ActorNormalClearInner(r,root);
  __asm ldmxcsr savedMx
  __asm frstor outer
 }
#else
 ok=ActorNormalClearInner(r,root);
#endif
 return ok;
}
