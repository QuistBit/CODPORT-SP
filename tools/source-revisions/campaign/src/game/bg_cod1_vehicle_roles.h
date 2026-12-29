#ifndef BG_COD1_VEHICLE_ROLES_H
#define BG_COD1_VEHICLE_ROLES_H
/* 3EBDD..3ECE6 stores the DObj indices in this physical order. */
enum {C1VT14_PLAYER,C1VT14_DETACH,C1VT14_POPOUT,C1VT14_BODY,
      C1VT14_TURRET,C1VT14_BARREL,C1VT14_FLASH,C1VT14_FLASH_11,C1VT14_FLASH_2,C1VT14_FLASH_22,
      C1VT14_WHEEL,C1VT14_COUNT=C1VT14_WHEEL+6};
#define C1VT14_NAMES \
 "tag_player","tag_detach","tag_popout","tag_body","tag_turret","tag_barrel", \
 "tag_flash","tag_flash_11","tag_flash_2","tag_flash_22", \
 "tag_wheel_front_left","tag_wheel_front_right","tag_wheel_back_left", \
 "tag_wheel_back_right","tag_wheel_middle_left","tag_wheel_middle_right"
#endif
