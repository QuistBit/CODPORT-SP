typedef struct {
    const char*script;int ok;
    unsigned before,after;
    int initialTop,initial[6],finalTop,finalStack[6],commands,queue[26];
    const char*function;
} Sample;
static const Sample sample[]={
#include "samples.inc"
};
enum { SAMPLE_COUNT=sizeof(sample)/sizeof(sample[0]) };
void inventory(void);
