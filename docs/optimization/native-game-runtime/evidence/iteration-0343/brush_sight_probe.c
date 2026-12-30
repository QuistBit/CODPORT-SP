/* Differential executable for the common GAME/ENGINE sight primitive. */
#include <stdio.h>
#include "cod1_path_sight.h"

int main(void) {
    float start[3], end[3], mins[3], maxs[3], origin[3];
    float brushMin[3], brushMax[3], normals[2][3], distances[2];
    C1PathSight shape;
    unsigned box, count, i;
    float enter, leave;
    int match;

    while (scanf_s("%u%u", &box, &count) == 2) {
        float *vectors[] = {start, end, mins, maxs, origin, brushMin, brushMax};
        if (box > 1 || count > 2)
            return 2;
        for (i = 0; i < sizeof(vectors) / sizeof(vectors[0]); ++i) {
            float *v = vectors[i];
            if (scanf_s("%f%f%f", &v[0], &v[1], &v[2]) != 3)
                return 3;
        }
        for (i = 0; i < count; ++i) {
            float *n = normals[i];
            if (scanf_s("%f%f%f%f", &n[0], &n[1], &n[2], &distances[i]) != 4)
                return 4;
        }
        if (box)
            C1PS_PrepareBox(&shape, start, end, mins, maxs, origin);
        else
            C1PS_Prepare(&shape, start, end, mins, maxs, origin);
        match = C1PS_Axes(&shape, brushMin, brushMax, &enter, &leave);
        for (i = 0; match && i < count; ++i) {
            match = box ? C1PS_BoxPlane(&shape, normals[i], distances[i], &enter, &leave)
                        : C1PS_Plane(&shape, normals[i], distances[i], &enter, &leave);
        }
        printf("%d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n", match,
            shape.start[0], shape.start[1], shape.start[2], shape.end[0], shape.end[1],
            shape.end[2], shape.extents[0], shape.extents[1], shape.extents[2]);
    }
    return 0;
}
