/* Separate real UI header context: bg_public.h is intentionally unguarded. */
#include <stddef.h>
#include <stdio.h>
#include "../../../src/ui/ui_local.h"
#if !defined(_M_IX86)
#error This layout witness requires MSVC x86.
#endif
_Static_assert(sizeof(void *) == 4, "production ABI requires 32-bit pointers");
#define SIZE_ROW(type) printf("    \"" #type "\": %lu", (unsigned long)sizeof(type))
#define OFFSET_ROW(type, member) printf("    \"" #type "." #member "\": %lu", (unsigned long)offsetof(type, member))
#define FIELD_ROW(type, member) printf("    \"" #type "." #member "\": %lu", (unsigned long)sizeof(((type *)0)->member))
#define CONSTANT_ROW(name) printf("    \"" #name "\": %lu", (unsigned long)(name))
#define NEXT() printf(",\n")
void LayoutUi(void) {
    printf("{\n  \"sizeof\": {\n");
    SIZE_ROW(uiInfo_t); NEXT();
    SIZE_ROW(displayContextDef_t); NEXT();
    SIZE_ROW(menuDef_t); NEXT();
    SIZE_ROW(itemDef_t); NEXT();
    SIZE_ROW(windowDef_t); NEXT();
    SIZE_ROW(rectDef_t);
    printf("\n  },\n  \"offsetof\": {\n");
    OFFSET_ROW(uiInfo_t, uiDC); NEXT();
    OFFSET_ROW(uiInfo_t, uiDC.cursorx); NEXT();
    OFFSET_ROW(uiInfo_t, uiDC.cursory); NEXT();
    OFFSET_ROW(uiInfo_t, uiDC.realTime); NEXT();
    OFFSET_ROW(displayContextDef_t, cursorx); NEXT();
    OFFSET_ROW(displayContextDef_t, cursory); NEXT();
    OFFSET_ROW(displayContextDef_t, realTime); NEXT();
    OFFSET_ROW(displayContextDef_t, frameTime); NEXT();
    OFFSET_ROW(menuDef_t, window); NEXT();
    OFFSET_ROW(menuDef_t, window.flags); NEXT();
    OFFSET_ROW(menuDef_t, window.name); NEXT();
    OFFSET_ROW(menuDef_t, window.rect); NEXT();
    OFFSET_ROW(menuDef_t, items); NEXT();
    OFFSET_ROW(menuDef_t, itemCount); NEXT();
    OFFSET_ROW(menuDef_t, cursorItem); NEXT();
    OFFSET_ROW(itemDef_t, window); NEXT();
    OFFSET_ROW(itemDef_t, window.flags); NEXT();
    OFFSET_ROW(itemDef_t, window.name); NEXT();
    OFFSET_ROW(itemDef_t, window.rect); NEXT();
    OFFSET_ROW(itemDef_t, textRect); NEXT();
    OFFSET_ROW(itemDef_t, type); NEXT();
    OFFSET_ROW(itemDef_t, parent); NEXT();
    OFFSET_ROW(itemDef_t, action);
    printf("\n  },\n  \"field_bytes\": {\n");
    FIELD_ROW(displayContextDef_t, cursorx); NEXT();
    FIELD_ROW(displayContextDef_t, cursory); NEXT();
    FIELD_ROW(displayContextDef_t, realTime); NEXT();
    FIELD_ROW(menuDef_t, window.flags); NEXT();
    FIELD_ROW(menuDef_t, window.name); NEXT();
    FIELD_ROW(menuDef_t, window.rect); NEXT();
    FIELD_ROW(menuDef_t, items); NEXT();
    FIELD_ROW(menuDef_t, items[0]); NEXT();
    FIELD_ROW(menuDef_t, itemCount); NEXT();
    FIELD_ROW(menuDef_t, cursorItem); NEXT();
    FIELD_ROW(itemDef_t, type); NEXT();
    FIELD_ROW(itemDef_t, parent); NEXT();
    FIELD_ROW(itemDef_t, action);
    printf("\n  },\n  \"constants\": {\n");
    CONSTANT_ROW(WINDOW_HASFOCUS); NEXT();
    CONSTANT_ROW(WINDOW_VISIBLE); NEXT();
    CONSTANT_ROW(WINDOW_DECORATION); NEXT();
    CONSTANT_ROW(WINDOW_MOUSEOVER); NEXT();
    CONSTANT_ROW(WINDOW_MOUSEOVERTEXT); NEXT();
    CONSTANT_ROW(WINDOW_FORCED); NEXT();
    CONSTANT_ROW(WINDOW_POPUP); NEXT();
    CONSTANT_ROW(MAX_MENUS); NEXT();
    CONSTANT_ROW(MAX_MENUITEMS); NEXT();
    CONSTANT_ROW(MAX_OPEN_MENUS);
    printf("\n  }\n  }");
}
