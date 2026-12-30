/* E0577 single-process observation. This structure is excluded from the
 * ordinary candidate. No runtime decisions consult any of these fields. */
static struct {
    unsigned phase,accepts,last,origins,angles,tagSlot;
} lookTrace577;
#define MARK577(n) (lookTrace577.phase=(n))
