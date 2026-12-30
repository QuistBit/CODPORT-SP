X47View X48Runtime(const GscRuntime*r,uint64_t session,uint64_t runtime,uint64_t catalog,
 const GscEntityExecutionCertificate*cert,const GscMapExecutionCertificate*bootstrap){
 X47View z={0};
 if(!r||!runtime||r->array_token!=runtime||!catalog||r->animation_namespace.identity!=catalog||
    r->now_ms||r->r237_vm_bucket_ms||r->r237_frame_generation||r->r237_frame_open){
  z.kind=-5;return z;
 }
 if(!r->r243_controller_enabled||!r->r243_next_main_receipt){z.kind=-6;return z;}
 return x47_read(r,session,cert,bootstrap);
}
