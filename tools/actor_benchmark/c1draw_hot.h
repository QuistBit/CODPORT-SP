/* Private to the generated --hot overlay. No shared or VM structures. */
#ifndef C1_DRAW_HOT_H
#define C1_DRAW_HOT_H
#define C1PERF_DRAW_HOT 1
typedef struct {
    int viewTime, scene, hud, portal, stage, shader, fog, passes, primitives;
    int vertices, indexes, batchIndexes, subset, hModel, tex[2];
    unsigned state;
    char pass[24], material[128], model[128], image[2][128];
} C1DrawInfo;

void C1Draw_Source(const void *surface, int ownerNum, unsigned lo, unsigned hi,
                   unsigned generation, int sample, int handle, unsigned part,
                   int lod, unsigned local, int shader, const char *model);
void C1Draw_Clear(void);
void C1Draw_Append(const void *surface, int indexes);
C1DrawInfo *C1Draw_End(void);
void C1Draw_SplitBegin(unsigned state,int shader,const char *material,int tex,int view,
                       int vertices,int indexes,void (*finish)(void));
#endif
