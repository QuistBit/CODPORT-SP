typedef struct {
    const char*name,*script;
    int ok,count;
} Sample;
static const Sample sample[]={
#include "samples.inc"
};
enum { SAMPLE_COUNT=sizeof(sample)/sizeof(sample[0]) };
void inventory(void);
