/* The control executor preserves exact lookup direction. Stack bytecode
 * carries key ordinals. Host-side named bindings use the same lexical map. */
static int frame_local_match55(const char *candidate,const char *name,char first,char second){
    if(candidate[0]!=first)return 0;
    if(!first)return 1;
    if(candidate[1]!=second)return 0;
    return !second||!strcmp(candidate+2,name+2);
}
static int frame_classic_find55(const Local *locals,int count,const char *name,int reverse){
    int n;char first=name[0],second=first?name[1]:0;
    if(reverse){
        for(n=count-1;n>=0;n--)
            if(frame_local_match55(locals[n].name,name,first,second))return n;
    }else{
        for(n=0;n<count;n++)
            if(frame_local_match55(locals[n].name,name,first,second))return n;
    }
    return -1;
}
