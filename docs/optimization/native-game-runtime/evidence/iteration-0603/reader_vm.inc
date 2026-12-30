int gsc_placed_postcohort_reader(int (*read)(void*)){
    return read==placed_late_session_current;
}
