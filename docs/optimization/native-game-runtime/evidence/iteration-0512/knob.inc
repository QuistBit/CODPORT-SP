/* 200370F0 checks the receiver before the optional descending GetFloat calls
 * and GetAnim(0). A validation callback can release the operand arena. Keep
 * only the numeric representation and typed animation identity across it. */
typedef struct {
    int kind;
    uint32_t object;
    uint64_t token;
    struct { int kind,integer,exact; int32_t value; float number; } arg[3];
} R232MapKnobOperands;
_Static_assert(sizeof(R232MapKnobOperands)<=sizeof(Value),"reuse the command's operand storage");
static void map_knob_save(R232MapKnobOperands*s,const Value*args,int argc){
    int i;
    s->kind=args[0].kind;s->object=args[0].object;s->token=args[0].object_token;
    for(i=1;i<argc;i++){
        s->arg[i-1].kind=args[i].kind;
        s->arg[i-1].integer=args[i].integer;
        s->arg[i-1].exact=args[i].integer_exact;
        s->arg[i-1].value=args[i].integer_value;
        memcpy(&s->arg[i-1].number,&args[i].number,sizeof(float));
    }
}
#if defined(_MSC_VER)
__declspec(noinline)
#endif
static int map_knob_get(GscRuntime*r,const R232MapKnobOperands*s,int argc,int line,GscActorAnimationRequest*q){
    Value v={0};
    int i;
    q->scalar_bits[0]=0x3f800000;q->scalar_bits[1]=0x3e4ccccd;q->scalar_bits[2]=0x3f800000;
    for(i=argc-2;i>=0;i--){
        uint32_t b;
        v.kind=s->arg[i].kind;v.integer=s->arg[i].integer;
        v.integer_exact=s->arg[i].exact;v.integer_value=s->arg[i].value;
        memcpy(&v.number,&s->arg[i].number,sizeof(float));
        if(!native_getfloat_numeric_bits(&v,GSC_FLOAT_ROUND_NEAREST,&b)||
           (b>>31&&(b&0x7fffffffu))||((b>>23)&255)==255||
           ((b&0x7fffffffu)&&!((b>>23)&255)))
            return rfail(r,line,"map knob GetFloat(%d) requires a finite nonnegative number",i+1);
        q->scalar_bits[i]=b;
    }
    v.kind=s->kind;v.object=s->object;v.object_token=s->token;
    return actor_animation_binding(r,&v,line,q->animation);
}
