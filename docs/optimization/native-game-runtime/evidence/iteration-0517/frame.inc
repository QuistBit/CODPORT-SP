   /* 335D5 stores only the requested reference. The controller, not the
    * script setter, owns the separate active identity and time (21940).
    * Other classes and modes need their own real controller inputs. */
   int live=G_Cod1EntitySameAllocation(&next.target);
   if(live){
    if(!g_entities[next.target.slot].classname||strcmp(g_entities[next.target.slot].classname,"script_origin"))return 0;
    if(!C1TT_BeginTarget(&next.tracking,((uint64_t)next.target.generation<<32)|((uint64_t)next.target.slot+1),now))return 0;
   }
   if(!live||
      !C1TT_Aim
