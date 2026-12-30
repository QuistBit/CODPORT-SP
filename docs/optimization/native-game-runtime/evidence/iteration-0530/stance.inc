/* GAME 20031CE0 reads client +0x0C. The port carries the two bits in
 * different positions. Permissions, desired stance and animation are not
 * sources of the current player stance. Both bits means prone. */
static const char *PlayerStanceName(int flags) {
    return (flags&PMF_COD1_PRONE)?"prone":(flags&PMF_DUCKED)?"crouch":"stand";
}
static int PlayerMapStanceRead(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,int (*current)(void *),void *lease) {
    const int mask=PMF_COD1_PRONE|PMF_DUCKED;
    const GscEntityRef ref=input->player;
    const gclient_t *client;
    cod1PlayerLifetime_t live;
    int now=level.time,bits,ok;
    if(input->now_ms<0||input->value||input->number!=0.0f||input->weapon[0]||
       !PlayerNativePlayer(&ref)||!G_Cod1PlayerLifetimeRead(&ref,&live))goto refused;
    client=g_entities[ref.slot].client;
    bits=client->ps.pm_flags&mask;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    ok=current(lease)==1&&cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&
       level.time==now&&PlayerNativePlayer(&ref)&&g_entities[ref.slot].client==client&&
       G_Cod1PlayerLifetimeSameCompleted(&live)&&(client->ps.pm_flags&mask)==bits;
    if(ok){
        memset(output,0,sizeof(*output));output->kind=GSC_PLAYER_RESULT_STRING;
        strcpy(output->text,PlayerStanceName(bits));
    }
    cod1PlayerNativeBusy=0;
    if(ok)return 1;
refused:
    EntityError(error,size,"getstance requires a current player and a stable stance");
    return 0;
}
