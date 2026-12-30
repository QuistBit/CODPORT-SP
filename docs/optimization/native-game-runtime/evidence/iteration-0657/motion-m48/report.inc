/* Inside M47Take after the successful M47Check, before returning the route.
 * Save the role before any output. Do not retain or consume a result after logging. */
{
    M47Identity held=m47.id;
    uint64_t stamp=m47.stamp;
    M48Value v=M48Preview(held,stamp);
    int role=held.outer.slot==held.subject.slot?1:2;
    if(stamp!=m47.stamp || memcmp(&held,&m47.id,sizeof(held)) || !M47Check(e))return 0;
    G_Printf("[M48] t=%d outer=%u slot=%u role=%d serial=%llu status=%d input=%08x,%08x base=%08x,%08x,%08x world=%08x goal=%08x clock=%d,%d,%llu,%llu,%llu bodyTick=%d valid=%d projected=%08x,%08x,%08x grant=0\n",
       held.now,held.outer.slot,held.subject.slot,role,(unsigned long long)held.serial,
       v.status,v.f4,v.f8,v.oldPitch,v.oldYaw,v.copy,v.body,v.goal,v.clockActive,v.clockTick,
       (unsigned long long)v.clockLease,(unsigned long long)v.clockRuntime,
       (unsigned long long)v.clockCatalog,v.bodyTick,v.valid,v.nextBody,v.nextPitch,v.nextYaw);
    return role;
}
