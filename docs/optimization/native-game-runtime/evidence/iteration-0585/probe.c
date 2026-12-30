/* Production reference and allocation checks. Map generations are
 * controlled inputs. No graph or actor side tables are replaced here. */
#include "gsc_host/g_cod1_entity_host.c"
void beginEntities(unsigned epoch){
    unsigned i;
    cod1EntityEpoch=epoch;cod1EntityReady=cod1EntityActive=1;
    for(i=145;i<=150;i++)cod1EntityGeneration[i]=epoch+i;
}
void replaceEntity(unsigned slot){cod1EntityGeneration[slot]++;}
