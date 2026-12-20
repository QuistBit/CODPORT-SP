#ifndef COD1_XANIM_SCRIPTED_H
#define COD1_XANIM_SCRIPTED_H

#include "cod1_xanim_commands.h"

/* One normal scripted start owns both the fade of the former body and
 * the new named leaf. Neither operation alone is a publishable result.
 * An ordinary SET preserves the phase of a reused leaf. */
static int C1XAnimScriptedBodyStage(c1XAnimTxn_t *tx,unsigned root,unsigned clip,
                                   unsigned token,const c1anm14Metadata_t *const *meta) {
    const c1XAnimTree_t *tree;
    c1XAnimCommand_t clear={C1XANIM_CLEAR_CHILDREN,root,0,0,0,.2f,0,0};
    c1XAnimCommand_t start={C1XANIM_SET,clip,0,token,1,.2f,1,0};
    if(!tx||tx->failed)return 0;
    tree=tx->tree;
    if(!tree||!root||root>=tree->count||!clip||clip>=tree->count||
       !tree->defs[root].children||tree->defs[clip].children||
       !C1AGT14_Descendant(tree->defs,clip,root)||!token||token>UINT16_MAX||
       !meta||!meta[clip]||!C1AGM14_Valid(meta[clip]))return C1XAnimFail(tx);
    return C1XAnimCommandStage(tx,&clear,meta)&&C1XAnimCommandStage(tx,&start,meta);
}

#endif
