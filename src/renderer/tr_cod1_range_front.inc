static char rtFrameName[48];
static int rtFrameTGA;
void R_RangeCancel(void) {
    *rtFrameName=0;
}
void R_RangeCapture_f(void) {
    const char *name=ri.Cmd_Argv(1);
    int i;
    if (*rtFrameName) {
        ri.Printf(PRINT_WARNING,"[render_test] stage=capture reason=pending\n");
        return;
    }
    for (i=0;name[i];i++) {
        char c=name[i];
        if (!((c>='0'&&c<='9') || (c>='a'&&c<='z') || (c>='A'&&c<='Z') ||
              c=='-' || c=='_')) break;
    }
    if (!i || i>=(int)sizeof(rtFrameName) || name[i] || ri.Cmd_Argc()>3 ||
        (ri.Cmd_Argc()==3 && Q_stricmp(ri.Cmd_Argv(2),"tga"))) {
        ri.Printf(PRINT_ALL,"rt_capture <safe_basename> [tga]\n"); return;
    }
    Q_strncpyz(rtFrameName,name,sizeof(rtFrameName));
    rtFrameTGA=ri.Cmd_Argc()==3;
}
static void R_RangeFinish(rtFrameCommand_t *cmd) {
    char path[MAX_OSPATH];
    int i,w=cmd->width,h=cmd->height;
    byte *pixels=cmd->rgba;
    Com_sprintf(path,sizeof(path),"screenshots/%s.%s",rtFrameName,rtFrameTGA?"tga":"jpg");
    R_RangeCancel();
    if (cmd->copied==1) {
        if (tr.overbrightBits>0 && glConfig.deviceSupportsGamma) R_GammaCorrect(pixels,w*h*4);
        if (rtFrameTGA) {
            byte *header=pixels-18;
            memset(header,0,18); header[2]=2; header[12]=(byte)w; header[13]=(byte)(w>>8);
            header[14]=(byte)h; header[15]=(byte)(h>>8); header[16]=24;
            for (i=0;i<w*h;i++) {
                byte r=pixels[i*4],g=pixels[i*4+1],b=pixels[i*4+2];
                pixels[i*3]=b; pixels[i*3+1]=g; pixels[i*3+2]=r;
            }
            ri.FS_WriteFile(path,header,18+w*h*3);
        } else {
            ri.FS_WriteFile(path,pixels,1);
            SaveJPG(path,95,w,h,pixels);
        }
        ri.Printf(PRINT_ALL,"[render_test] stage=capture w=%d h=%d path=%s\n",w,h,path);
    } else {
        ri.Printf(PRINT_WARNING,"[render_test] stage=capture reason=backbuffer code=%d\n",cmd->copied);
    }
    free(pixels-18);
}
