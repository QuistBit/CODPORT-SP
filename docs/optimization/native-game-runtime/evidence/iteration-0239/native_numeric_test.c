/* Complete original functions run only in declared empty-input, valid-stack
 * contexts. Original bytes stay in a private local image, never this source. */
#include <stddef.h>
#include "gsc_fixture.c"
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <intrin.h>
void G_Printf(const char *format,...) {va_list a;va_start(a,format);vfprintf(stderr,format,a);va_end(a);}
#define CHECK(x) do {if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
typedef struct {uint32_t payload,tag;} NativeCell;
typedef void (__cdecl *NativePush)(uint32_t);
static NativeCell cells[16],before[16];
static unsigned long cases,float_cases,int_cases;
static unsigned char *image,*native_code;
static void *foreign_guard;
static NativePush native_float,native_int;
/* GENERATED_NATIVE_LOADER */
static uint32_t rng=0x9e3779b9u;
static uint32_t random_bits(void){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
static unsigned short cw_read(void){unsigned short v;__asm {fnstcw v} return v;}
static unsigned short sw_read(void){unsigned short v;__asm {fnstsw v} return v;}
static unsigned mx_read(void){unsigned v;__asm {stmxcsr v} return v;}
static void cw_write(unsigned short v){__asm {fldcw v}}
static void mx_write(unsigned v){__asm {ldmxcsr v}}
static void one(uint32_t bits,int integer,int slot,int inputs){
    volatile uint32_t *in=(volatile uint32_t *)(image+0x66cef8);
    volatile NativeCell **top=(volatile NativeCell **)(image+0x66cf90);
    volatile uint32_t *count=(volatile uint32_t *)(image+0x66cfd4);
    volatile NativeCell **limit=(volatile NativeCell **)(image+0x668e68);
    NativePush call=integer?native_int:native_float;
    StackStrings strings={0};StackValue packed={0};Value host={0},restored;
    unsigned short cw,sw;unsigned mx;int n;uint32_t got;
    memset(cells,0xa7,sizeof(cells));
    for(n=0;n<inputs;n++){cells[slot+n].tag=n%2?4:5;cells[slot+n].payload=0xdead0000u+n;}
    memcpy(before,cells,sizeof(cells));
    *in=inputs;*count=37;*top=&cells[slot+inputs-1];*limit=&cells[slot];
    cw=cw_read();sw=sw_read();mx=mx_read();call(bits);
    CHECK(cw_read()==cw && sw_read()==sw && mx_read()==mx);
    CHECK(*in==0 && *count==38 && *top==&cells[slot]);
    CHECK(cells[slot].payload==bits && cells[slot].tag==(integer?5u:4u));
    for(n=0;n<16;n++)if(n!=slot)CHECK(!memcmp(&cells[n],&before[n],sizeof(cells[n])));
    if(integer){
        /* The port's cached float is not the authoritative integer payload. */
        scalar_integer(&host,scalar_signed(bits));
        CHECK(host.integer==1 && host.integer_exact==1 && (uint32_t)host.integer_value==bits);
    }else{
        host.kind=V_NUMBER;memcpy(&host.number,&bits,4);
    }
    CHECK(stack_value_pack(&strings,&host,&packed));
    CHECK(stack_value_read(&strings,&packed,&restored));
    CHECK(!memcmp(&host,&restored,sizeof(host)) && strings.live==0 && strings.capacity==0);
    if(integer)CHECK(restored.integer==1 && restored.integer_exact==1 && (uint32_t)restored.integer_value==bits);
    else {memcpy(&got,&restored.number,4);CHECK(got==bits && restored.integer==0 && restored.integer_exact==0);}
    stack_value_clear(&strings,&packed);stack_strings_destroy(&strings);
    cases++;if(integer)int_cases++;else float_cases++;
}
int main(int argc,char **argv){
    static const uint32_t edge[]={0,0x80000000u,1,0x80000001u,0x007fffffu,0x00800000u,
      0x7f7fffffu,0xff7fffffu,0x7f800000u,0xff800000u,0x7fc00000u,0x7fa00001u,
      0xffa12345u,0x7fffffffu,0xffffffffu,0x3f800000u,0xbf800000u,0x4b800001u,
      0x01000001u,0x7ffffffeu,0x80000001u};
    const unsigned short pc[]={0,0x0200,0x0300};const int inputs[]={0,1,3};
    unsigned short old_cw=cw_read();unsigned old_mx=mx_read();int p,rc,n,k,slot,a;
    CHECK(sizeof(void*)==4 && sizeof(NativeCell)==8 && argc==2);
    load_original(argv[1]);
    for(p=0;p<3;p++)for(rc=0;rc<4;rc++){
        cw_write((unsigned short)((old_cw&~0x0f00u)|pc[p]|(rc<<10)|0x003fu));
        mx_write((old_mx&~0x6000u)|(rc<<13)|0x1f80u);
        for(n=0;n<21+2048;n++){
            uint32_t bits=n<21?edge[n]:random_bits();
            for(k=0;k<2;k++)for(slot=1;slot<=6;slot+=5)for(a=0;a<3;a++)one(bits,k,slot,inputs[a]);
        }
    }
    cw_write(old_cw);mx_write(old_mx);CHECK(VirtualFree(native_code,0,MEM_RELEASE));CHECK(VirtualFree(foreign_guard,0,MEM_RELEASE));free(image);
    printf("PASS numeric_publication_cases=%lu float=%lu integer=%lu profiles=12 stack_positions=2 input_counts=0,1,3 numeric_inputs_only=1 native_AddFloat=24 native_AddInt=24 native_push=316 tag_payload=PASS neighboring_cells=PASS native_FP_controls_status=PASS compact_roundtrip=PASS heap_string_allocations=0\n",cases,float_cases,int_cases);
    return 0;
}
