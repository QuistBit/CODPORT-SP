    if(mapped&&lease.entity.slot==178){
        G_Printf("[E0649 assign] t=%d frame=%d slot=%u serial=%llu n=%llu authored=%u physical=%u status=%d receipt=%llu current=%llu xyz=%.9g,%.9g,%.9g yaw=%.9g stored=%.9g raw=%.9g,%.9g,%.9g\n",
            now,level.framenum,(unsigned)lease.entity.slot,(unsigned long long)lease.serial,(unsigned long long)goal.assignment,
            (unsigned)goal.node.index,node.physical,node.status,(unsigned long long)node.receipt,
            (unsigned long long)cod1Actors[lease.actorIndex].goalGraphReceipt,node.position[0],node.position[1],node.position[2],
            node.yaw,cod1Sentients[lease.sentientIndex].defaults.cell0020,cod1Sentients[lease.sentientIndex].rawGoal.position[0],
            cod1Sentients[lease.sentientIndex].rawGoal.position[1],cod1Sentients[lease.sentientIndex].rawGoal.position[2]);
    }
