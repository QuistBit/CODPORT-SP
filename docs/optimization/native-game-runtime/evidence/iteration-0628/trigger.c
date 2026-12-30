/* Select the feature switches for an isolated map. Use the real
 * constructor, including InitTrigger, the model bind and the link. */
#define G_Cod1NativeDamageTriggerSelected TestTriggerSelected
#define G_Cod1GscTestEntityEventsEnabled TestTriggerEvents
#include "g_trigger.c"
extern int touchTrial;
int TestTriggerSelected(void){return touchTrial>0&&(touchTrial&1);}
int TestTriggerEvents(void){return touchTrial!=0;}
