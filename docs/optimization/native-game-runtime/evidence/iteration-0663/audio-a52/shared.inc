/* Private synchronous GAME ledger. The two consumers must be rebuilt together. */
enum {A52CAP=16384,A52WIDTH=13};
typedef struct {
 unsigned rows[A52CAP][A52WIDTH],n,bad,index,phase,ordinal,depth;
 unsigned *open;
 const GscR237Profile53 *profile;
} A52Ledger;
extern A52Ledger A52Data;
