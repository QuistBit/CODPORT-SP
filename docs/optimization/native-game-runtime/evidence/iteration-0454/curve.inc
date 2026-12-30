#include <stdio.h>
void compare454(void){
    int wide,k;
    for(wide=0;wide<=1;wide++){
        FILE *f=fopen(wide?"wide.bin":"narrow.bin","wb");
        if(!f)abort();
#define SAMPLE454(a) for(k=0;k<=100;k++){float v=CP_Sample(a,sizeof(a)/sizeof(*a),k,wide);if(fwrite(&v,sizeof(v),1,f)!=1)abort();}
        SAMPLE454(duck)
        SAMPLE454(stand)
        SAMPLE454(prone)
        SAMPLE454(fastprone)
        SAMPLE454(rise)
#undef SAMPLE454
        if(fclose(f))abort();
    }
}
