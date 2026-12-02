#include <stdio.h>
#include "canonical_distance.h"

int main(int argc, char **argv) {
    unsigned char path[984];
    uint32_t bits;
    float distance;
    FILE *input;
    int ok;
    size_t n;
    if (argc != 2 || (input = fopen(argv[1], "rb")) == NULL) return 2;
    while ((n = fread(path, 1, sizeof(path), input)) == sizeof(path)) {
        bits = 0x7fc01234;
        memcpy(&distance, &bits, sizeof(bits));
        ok = C1DP_CanonicalDistance(path, sizeof(path), &distance);
        memcpy(&bits, &distance, sizeof(bits));
        printf("%d %08x\n", ok, (unsigned)bits);
    }
    ok = !ferror(input) && !n;
    fclose(input);
    return ok ? 0 : 1;
}
