/* Completed connection and player life, no pending spawn. */
#include "g_client.c"
void beginLife(GscEntityRef child){
 C1PlayerLife *r=cod1PlayerLife;
 memset(r,0,sizeof(*r));r->client=g_clients;r->born=r->receipt.entity=child;
 r->receipt.completion=42;r->activity=r->receipt.activity=43;r->link.revision=1;
}
void changeActivity(void){cod1PlayerLife->activity++;}
