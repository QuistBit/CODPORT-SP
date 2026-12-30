#include "../bg_cod1_inventory.h"
/* Validate the actual interaction pointer before the item is published.
 * The native descriptor row and the port index have different numbering. */
static int GscMapItemRegister(void *user,int wp,int index,uintptr_t row,int definition) {
    gitem_t *item;
    if(!GscMapItemCurrent(user)||wp<=0||wp>=WP_NUM_WEAPONS||
        bg_numItems<=0||bg_numItems>MAX_ITEMS||index<1||index>=bg_numItems||
        gscMapItems.itemIndex[wp]!=index||gscMapItems.itemRow[wp]!=row||
        row!=(uintptr_t)&bg_itemlist[index]||CW_WeaponRoot(wp)!=definition)return 0;
    item=&bg_itemlist[index];
    if(!item->classname||item->giType!=IT_WEAPON||item->giTag!=wp)return 0;
    RegisterItem(item);
    return 1;
}
