const void *RB_RangeCapture(const void *data) {
    rtFrameCommand_t *cmd=(rtFrameCommand_t *)data;
    const GLint settings[]={GL_PACK_ALIGNMENT,GL_PACK_ROW_LENGTH,GL_PACK_SKIP_ROWS,GL_PACK_SKIP_PIXELS};
    GLint saved[4],read=-1,draw=-1;
    GLenum status;
    int i;
    if (tess.numIndexes) RB_EndSurface();
    if (cmd->width!=glConfig.vidWidth || cmd->height!=glConfig.vidHeight ||
        !cmd->rgba || !qglReadBuffer || !qglPixelStorei || !qglReadPixels) {
        cmd->copied=-1; return cmd+1;
    }
    qglGetIntegerv(GL_DRAW_BUFFER,&draw);
    qglGetIntegerv(GL_READ_BUFFER,&read);
    for (i=0;i<4;i++) qglGetIntegerv(settings[i],saved+i);
    if (qglGetError()!=GL_NO_ERROR || read<0 ||
        (draw!=GL_BACK && draw!=GL_BACK_LEFT && draw!=GL_BACK_RIGHT)) {
        cmd->copied=-2; return cmd+1;
    }
    for (i=0;i<4;i++) qglPixelStorei(settings[i],i?0:1);
    qglReadBuffer((GLenum)draw);
    status=qglGetError();
    if (status==GL_NO_ERROR) {
        qglReadPixels(0,0,cmd->width,cmd->height,GL_RGBA,GL_UNSIGNED_BYTE,cmd->rgba);
        status=qglGetError();
    }
    qglReadBuffer((GLenum)read);
    for (i=0;i<4;i++) qglPixelStorei(settings[i],saved[i]);
    if (qglGetError()!=GL_NO_ERROR) cmd->copied=-4;
    else cmd->copied=status==GL_NO_ERROR?1:-3;
    return cmd+1;
}
