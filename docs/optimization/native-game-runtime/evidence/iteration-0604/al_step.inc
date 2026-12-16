{
    float fwd[3]={1,0,0},up[3]={0,0,1};
    ALab_Listener(listener_origin,fwd,up,0);
    assert(ALab_Active()&&S_Cod1LoadedALRender(s_paintedtime));
    assert(Sample_Source()==sampleSource);
    memset(paintbuffer,0,sizeof(paintbuffer));
    ALab_Render((int*)paintbuffer,count);
    assert(ALab_Active()&&Sample_Source()==sampleSource);
    assert(fabs(Sample_Cursor()-((total+count)%144896))<.001);
    for(k=0;k<count;k++){
      if(abs(paintbuffer[k].left)>256||abs(paintbuffer[k].right)>256)alNonzero++;
    }
    alBlocks++;
   }
