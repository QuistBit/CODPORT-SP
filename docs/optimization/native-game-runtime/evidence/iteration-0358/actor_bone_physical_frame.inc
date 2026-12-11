static void BonePhysicalFrameCases(void) {
    unsigned provider;
    uint64_t frame;
    for (provider = C1BONE_UNMOUNTED; provider <= C1BONE_DISMOUNT; ++provider) {
        c1aw14Pose_t dense;
        c1DObjBones_t *cache;
        uint64_t rows, revision, generation;
        BoneWorld();
        BoneInputs(provider);
        BoneDense(provider, &dense);
        CHECK(BoneQuery(boneLeases, provider, 54, boneOrigin, boneAngles, (float[16]){0}));
        for (frame = 11; frame <= 12; ++frame) {
            rows = boneCounts.sampledRows;
            cache = ActorGroupPrepareBones(boneLeases, boneTopology, &boneResource,
                boneBindings + provider - C1BONE_UNMOUNTED, provider, &cod1GenericUnmountedBank.look,
                boneWeights, bonePhases, NULL, 0, C1DOBJ_PLAN_ALL, frame);
            CHECK(cache && C1DObjAllReady(cache));
            CHECK(boneCounts.sampledRows == rows + BONE_ROWS);
            CHECK(!memcmp(cache->pose.matrix, dense.matrix, BONE_ROWS * sizeof(dense.matrix[0])));
            rows = boneCounts.sampledRows;
            generation = cache->generation;
            revision = cache->revision;
            CHECK(ActorGroupPrepareBones(boneLeases, boneTopology, &boneResource,
                boneBindings + provider - C1BONE_UNMOUNTED, provider, &cod1GenericUnmountedBank.look,
                boneWeights, bonePhases, NULL, 0, C1DOBJ_PLAN_ALL, frame) == cache);
            CHECK(cache->generation == generation && cache->revision == revision);
            CHECK(boneCounts.sampledRows == rows);
        }
    }
    puts("PASS physical frame groups=2 new_generations=4 warm_calls=4 rows_per_new_generation=55");
}
