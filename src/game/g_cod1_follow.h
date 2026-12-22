/* An entity goal can request a point along the target's friendly chain.
 * All slots are physical indices plus one in the same graph publication. */
#ifndef G_COD1_FOLLOW_H
#define G_COD1_FOLLOW_H
#include <stdint.h>
enum { COD1_FOLLOW_OCCUPANTS=36 };
typedef struct {
    uint64_t epoch,graph,serial;
    unsigned anchor,occupied[COD1_FOLLOW_OCCUPANTS],count;
    int now,minimum,maximum,refresh;
    float target[3],origin[3];
    unsigned previous;
    int sameTick,back;
} cod1FollowRequest_t;
typedef struct {
    unsigned anchor,destination;
    float position[3],radius,square;
    int kept;
} cod1FollowResult_t;
int G_Cod1FollowSelect(const cod1FollowRequest_t *,cod1FollowResult_t *);
#endif
