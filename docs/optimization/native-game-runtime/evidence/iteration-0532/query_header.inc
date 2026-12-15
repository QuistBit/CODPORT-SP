/* Reads have no command output, delete transaction or path-write rights.
 * A synchronous provider returns 1 only after handing its value to the same
 * VM request through the selected Session. No transient string pointers. */
typedef struct {
 GscEntityRef owner;
 uint64_t program;
 int now_ms,kind;
 char wheel[16];
} GscVehicleRead;
typedef struct {uint32_t speed;char material[16];} GscVehicleReading;
typedef struct {
 void*user;
 int(*invoke)(void*,const GscVehicleMethodRequest*,char*,size_t,int(*)(void*),void*);
 int(*read)(void*,const GscVehicleRead*,uint64_t);
} GscVehicleMethodHost;
int gsc_program_select_vehicle_reads(GscProgram*);
int gsc_vehicle_vm_origin(const GscRuntime*,const GscVehicleRead*,uint64_t);
int gsc_vehicle_vm_validate(const GscRuntime*,const GscVehicleRead*,uint64_t);
int gsc_vehicle_vm_finish(const GscRuntime*,const GscVehicleRead*,uint64_t,const GscVehicleReading*);
