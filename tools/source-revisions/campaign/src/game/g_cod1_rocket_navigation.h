#ifndef G_COD1_ROCKET_NAVIGATION_H
#define G_COD1_ROCKET_NAVIGATION_H
/* Internal GAME ownership. No network or saved entity layout changes. */
void G_Cod1PlayerRocketBorn(const GscEntityRef *owner, gentity_t *missile, int definition);
int G_Cod1ActorRocketLaunch(const GscEntityRef *owner, int definition, const float *origin,
                            const float *direction, GscEntityRef *out);
int G_Cod1RocketNavigation(const GscEntityRef *ref);
#endif
