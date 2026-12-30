    G_Printf("[E0647 REQUEST] now=%d slot=%u team=%d linked=%d planes=%u allowance=%.9g traverse=%d origin=%.9g,%.9g,%.9g target=%.9g,%.9g,%.9g graph=%llu path=%llu cache=%llu rawIndex=%u nearest=%d valid=%d fallback=%d\n",
     value.time,(unsigned)value.actor.slot,call.input.request.team,call.input.request.tagLinked,call.input.request.planeCount,
     value.moveAllowanceSquared,value.allowTraverse,call.input.request.origin[0],call.input.request.origin[1],call.input.request.origin[2],
     value.goal[0],value.goal[1],value.goal[2],(unsigned long long)call.input.graphReceipt,(unsigned long long)call.pathReceipt,
     (unsigned long long)call.nearestReceipt,(unsigned)call.nearestIndex,call.input.path.nearestNode,
     call.input.path.nearestValid,call.input.path.nearestFallback);
