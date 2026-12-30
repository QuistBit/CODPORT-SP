typedef struct {
    M47Identity id;
    uint64_t stamp;
    M48Value aim;
    int stable;
    unsigned blocks,expired,changed,effects;
    uint64_t chosen;
} M59Exchange;
