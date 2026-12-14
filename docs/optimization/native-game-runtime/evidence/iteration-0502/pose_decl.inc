/* Private completed-tick bank. Preserve original ordinals even with holes.
 * Index bytes are hints. Source identity and the issued stamp are authority. */
enum { C1POSE_COUNT=COD1_ACTOR_CAPACITY+C1MAP_BODY_COUNT };
typedef struct {
 uint32_t cells[6];
 GscEntityRef entity;
 uint64_t stamp;
} C1PoseRow;
typedef struct {
 C1PoseRow rows[C1POSE_COUNT];
 unsigned char index[MAX_GENTITIES];
 uint64_t stamp,epoch,generation;
 int now;
 unsigned count;
} C1PoseTable;
typedef struct {
 C1PoseTable side[2];
 uint64_t issued;
 unsigned front;
} C1PoseOwner;
