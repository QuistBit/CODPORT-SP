#include "g_items.c"
#include <assert.h>
void reset_items(void){memset(itemRegistered,0,sizeof(itemRegistered));}
int registered(gentity_t*e){
    assert(e->item>bg_itemlist&&e->item<bg_itemlist+bg_numItems&&e->item->giType==IT_WEAPON);
    return itemRegistered[e->item-bg_itemlist];
}
