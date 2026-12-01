/* Uses the shipping snapshot loop and reliable sequencing assembled by the runner. */
#ifdef NDEBUG
#undef NDEBUG
#endif
#define main historical_snapshot_fixture_main
#include "cod1_snapshot_command_order_test.c"
#undef main

static void replay_pair(int a, int b, int draw, int expects_transition, int callback) {
    setup(GT_SINGLE_PLAYER, callback);
    first.serverTime = a;
    second.serverTime = b;
    cg.time = draw;
    CG_ProcessSnapshots();
    assert(popup_count == 1 && setup_at_popup == 0);
    check_sequence(22);
    if (callback == CLEAR_BOTH) {
        assert(!cg.snap && !cg.nextSnap && !transitions);
        return;
    }
    assert(transitions == expects_transition);
    assert(cg.snap == (expects_transition ? &second : &first));
    assert(cg.nextSnap == (expects_transition ? NULL : &second));
    assert(cg.time == (expects_transition && draw < b ? b : draw));
    CG_ProcessSnapshots();
    check_sequence(22);
    assert(popup_count == 1 && transitions == expects_transition);
}

int main(int argc, char **argv) {
    int count = 0, equal = 0, passed = 0;
    int session, frame, a, b, current, candidate;
    FILE *rows;
    assert(argc == 2);
    rows = fopen(argv[1], "r");
    assert(rows);
    while (fscanf(rows, "%d %d %d %d %d %d", &session, &frame, &a, &b, &current, &candidate) == 6) {
        assert(a < b && a <= current && current < b && candidate >= b);
        replay_pair(a,b,current,0,KEEP);
        replay_pair(a,b,candidate,1,KEEP);
        replay_pair(a,b,candidate,0,CLEAR_BOTH);
        ++count;
        if (candidate == b) ++equal; else ++passed;
    }
    assert(feof(rows));
    fclose(rows);
    assert(count == 77 && equal == 47 && passed == 30);
    /* Late acceptance / restore can leave the candidate behind A.
     * Exercise the actual loop with a future B; it advances and clamps to B. */
    replay_pair(1400,1450,1300,1,KEEP);
    printf("77 recorded crossings of B (%d at B, %d later), two displays and reentrant "
           "delivery per case; 1 backward-start counterexample passed\n", equal, passed);
    return 0;
}
