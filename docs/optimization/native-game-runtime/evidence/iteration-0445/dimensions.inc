/* ClientSpawn is the sole writer of the player's base movement profile.
 * The current collision hull can change in Pmove without changing PS bounds.
 * Keep RTCW's origin relative to the feet and its existing snapshot fields. */
static void G_PlayerSpawnDimensions(gentity_t *ent,gclient_t *client) {
    playerState_t *ps=&client->ps;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    int slot=Cod1PlayerLifeSlot(ent);
    if(slot>=0 && slot<level.maxclients && level.clients==g_clients &&
       client==ent->client && G_Cod1MapEntities() && g_gametype.integer==GT_SINGLE_PLAYER &&
       Cod1PlayerLifeSelection(ent,slot) && client->sess.sessionTeam!=TEAM_SPECTATOR) {
        const int feet=-24;
        VectorSet(ent->r.mins,-15,-15,feet);
        VectorSet(ent->r.maxs,15,15,feet+72);
        ps->crouchViewHeight=feet+40;
        ps->standViewHeight=feet+60;
        ps->deadViewHeight=feet+8;
        ps->crouchMaxZ=feet+50;
        ps->viewheight=feet+60;
        ps->cod1EyeHeight=60;
        /* In this bridge zero target means no eye state. An initial
         * settled eye has a target but no running transition. */
        ps->cod1EyeTarget=60;
        ps->cod1EyeStart=ps->cod1EyeDown=0;
    } else
#endif
    {
        VectorCopy(playerMins,ent->r.mins);
        VectorCopy(playerMaxs,ent->r.maxs);
        ps->crouchViewHeight=CROUCH_VIEWHEIGHT;
        ps->standViewHeight=DEFAULT_VIEWHEIGHT;
        ps->deadViewHeight=DEAD_VIEWHEIGHT;
        ps->crouchMaxZ=ent->r.maxs[2]-(ps->standViewHeight-ps->crouchViewHeight);
    }
    VectorCopy(ent->r.mins,ps->mins);
    VectorCopy(ent->r.maxs,ps->maxs);
}
