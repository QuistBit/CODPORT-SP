/* Differential executable for the common V59 curve and terrain kernels. */
#include <stdio.h>
#include "v59/v59_path_mesh.h"
#include "v59/v59_path_curve.h"

int main(void) {
    unsigned type, box, variant, inward, i;
    float start[3], end[3], mins[3], maxs[3];
    static const float origin[3] = {0, 0, 0};
    C1PathSight shape;
    curve_plane planes[6] = {
        {{0, 0, 1, 0}}, {{1, 0, 0, 2}}, {{-1, 0, 0, 2}},
        {{0, 1, 0, 2}}, {{0, -1, 0, 2}}, {{0, 0, -1, 4}}
    };
    facet polygon = {0, 5, {1, 2, 3, 4, 5}};
    curve surface = {6, 1, planes, &polygon};
    triangle tri = {{0, 0, 1, 0}, {{0.125f, 0, 0, -0.25f}, {0, 0.125f, 0, -0.25f}},
        {-1, -1, -1}, {-1, -1, -1}};
    mesh terrain = {1, 0, 0, 0, &tri};
    unsigned char edges[1], vertices[1];
    int hit;

    while (scanf_s("%u%u%u%u", &type, &box, &variant, &inward) == 4) {
        float *vectors[] = {start, end, mins, maxs};
        for (i = 0; i < sizeof(vectors)/sizeof(vectors[0]); ++i) {
            float *v = vectors[i];
            if (scanf_s("%f%f%f", &v[0], &v[1], &v[2]) != 3)
                return 2;
        }
        if (box)
            C1PS_PrepareBox(&shape, start, end, mins, maxs, origin);
        else
            C1PS_Prepare(&shape, start, end, mins, maxs, origin);
        if (!type) {
            planes[0].p[1] = variant ? 0.6f : 0.0f;
            planes[0].p[2] = variant ? 0.8f : 1.0f;
            planes[5].p[1] = -planes[0].p[1];
            planes[5].p[2] = -planes[0].p[2];
            planes[1].p[0] = inward ? -1.0f : 1.0f;
            planes[1].p[3] = inward ? -2.0f : 2.0f;
            polygon.inward[0] = inward;
            hit = C1VCCurve(&shape, &surface, box);
        } else {
            terrain.down = variant;
            hit = box ? C1VMBoxMesh(&shape, &terrain, edges, vertices)
                      : C1VMMesh(&shape, &terrain, edges, vertices);
        }
        printf("%d\n", hit);
    }
    return 0;
}
