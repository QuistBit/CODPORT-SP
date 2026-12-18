typedef struct {
 GscEntityRef ref;
 int previous,now,gameFrame;
 uint64_t session,early,program,runtime,catalog,actor,identity,controller,aux,tree,record,init;
} C141Seal;
int C141Read(C141Seal*);
int C141Held(const C141Seal*,int);
void C141Dispatch(const C141Seal*);
