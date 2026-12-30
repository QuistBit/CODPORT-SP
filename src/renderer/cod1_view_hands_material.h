/* The unselected first-person hand rigs use a four-surface placeholder.
 * The US model supplies the same hand/sleeve order as the existing view
 * loaders. Preserve explicit skins, attachments and all other topologies. */
#ifndef COD1_VIEW_HANDS_MATERIAL_H
#define COD1_VIEW_HANDS_MATERIAL_H
#include "cod1_xmodel14.h"

static const char *C1VM14_DefaultHandLod(const char *name,int selected) {
    if(selected || !name)return NULL;
    if(!strcmp(name,"viewmodel_hands_new"))return "viewmodel_hands_new4";
    if(!strcmp(name,"viewmodel_hands_sten"))return "viewmodel_hands_sten4";
    return NULL;
}

/* Return the leaf only. Each caller retains its usual path validation. */
static const char *C1VM14_Skin0(const xm14Model *model,const char *name,
                               int selected,unsigned part,unsigned surface) {
    static const char hand[XM14_NAME]="viewhands@hand.dds";
    static const char sleeve[XM14_NAME]="viewsleeves_new.tga";
    const char *lod,*original;
    int i;
    if(!model || model->ns[0]<=0 || surface>=(unsigned)model->ns[0] ||
       surface>=XM14_SURFS)return NULL;
    original=model->skin[0][surface];
    lod=part?NULL:C1VM14_DefaultHandLod(name,selected);
    if(!lod || model->ns[0]!=4 || model->ns[1] || model->ns[2] ||
       strcmp(model->lod[0],lod))return original;
    for(i=0;i<4;i++)if(strcmp(model->skin[0][i],"viewhands@default.jpg"))return original;
    return surface<2?hand:sleeve;
}
#endif
