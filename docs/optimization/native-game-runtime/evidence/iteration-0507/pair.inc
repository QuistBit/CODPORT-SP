typedef struct {int slot,valid,fallback,x,traces,outSlot,outValid,outFallback;} PointSample;
typedef struct {PointSample self,target;int values[4],gate[4];} PairSample;
static const PairSample pairSamples[]={
#include "samples.inc"
};
static PairSample sample(int k){
    PairSample p=pairSamples[k<244?k:0];
    if(k==245 || k>=248){
        p.self=(PointSample){9,1,0,-100,2,4,1,0};
        p.target=(PointSample){0,0,0,240,0,3,1,0};
        p.values[0]=2;p.values[1]=1;p.gate[3]=1;
    }
    if(k==246){
        p.self=(PointSample){0,0,0,800,0,0,1,1};p.gate[3]=1;
    }
    if(k==247){
        p.gate[0]=p.gate[1]=p.gate[2]=1;
    }
    return p;
}
void inventory(void);
