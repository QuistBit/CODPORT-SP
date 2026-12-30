#ifndef BG_COD1_VEHICLE_ORDNANCE_H
#define BG_COD1_VEHICLE_ORDNANCE_H
/* A CW row is independent of the player's weapon slots. time2 has 32
 * bits on the wire. The registered id and native event travel together.
 * Event 0 identifies a flying round. Its terminal replaces this word. */
#define C1VO14_TAG 0x56530000u
static int C1VO14_Word(int item,int event){
 if(item<=0||item>63||(event!=0&&event!=0x9f&&event!=0xa9&&event!=0xaa))return 0;
 return (int)(C1VO14_TAG|((unsigned)event<<8)|(unsigned)item);
}
static int C1VO14_Item(int word,int event){
 int i=word&255;
 return word&&word==C1VO14_Word(i,event)?i:0;
}
typedef struct C1VFire14Muzzle {float axis[3][3],origin[3];} C1VFire14Muzzle;
typedef struct C1VFire14Rocket {
 float origin[3],velocity[3],angles[3];
 int baseTime,due;
} C1VFire14Rocket;
#endif
