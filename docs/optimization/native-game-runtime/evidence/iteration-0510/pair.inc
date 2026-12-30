typedef struct {
    const char*script;int ok;
    const char*name;int original;
    unsigned target[3],end[3],mins[3],maxs[3];
} Sample;
static const Sample sample[]={
#include "samples.inc"
};
enum { SAMPLE_COUNT=sizeof(sample)/sizeof(sample[0]) };
void inventory(void);
