int gsc_session_enemy_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_ACTOR_CAN_ATTACK_ENEMY_NODE);
}
