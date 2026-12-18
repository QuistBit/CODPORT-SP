/* Private synchronous caller contract. No access to VM state or durable grants. */
typedef struct {
 GscEntityRef ref;
 uint64_t actor,session,early,program,runtime,catalog;
 int (*rootCurrent)(uint64_t);
} X51Input;
