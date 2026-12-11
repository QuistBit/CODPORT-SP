/* Differential executable for the common native sight primitive. */
#include <stdio.h>
#include "cod1_path_sight.h"

int main(void) {
    float start[3], end[3], mins[3], maxs[3], origin[3], targetMins[3], targetMaxs[3];
    unsigned capsule, axis;
    while (scanf_s("%u", &capsule) == 1) {
        float *vectors[] = {start, end, mins, maxs, origin, targetMins, targetMaxs};
        for (axis = 0; axis < sizeof(vectors)/sizeof(vectors[0]); ++axis)
            if (scanf_s("%f%f%f", &vectors[axis][0], &vectors[axis][1], &vectors[axis][2]) != 3)
                return 2;
        printf("%d\n", C1PS_BoxTarget(start,end,mins,maxs,origin,targetMins,targetMaxs,capsule));
    }
    return 0;
}
