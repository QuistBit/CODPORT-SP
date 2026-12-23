/* GAME-only player endpoint. Lifetime identities never leave this DLL. */
#ifndef G_COD1_CAMPAIGN_PLAYER_API_H
#define G_COD1_CAMPAIGN_PLAYER_API_H
#include "g_cod1_campaign_player.h"
#include "g_cod1_player_lifetime.h"
int G_Cod1CampaignPlayerCapture(const cod1PlayerLifetime_t *,const char *,
    uint32_t,cod1CampaignPlayer_t *);
int G_Cod1CampaignPlayerRestore(const cod1PlayerLifetime_t *,const char *,
    uint32_t,const cod1CampaignPlayer_t *,int (*)(int,char *,size_t),
    int (*)(void),char *,size_t);
#endif
