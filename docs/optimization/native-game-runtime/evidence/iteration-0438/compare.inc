/* Independent original rows. Use the actual immutable clip loaded by this run.
 * Mutate channel names only in private copies. Tracks remain borrowed. */
static void compareMissing(cdTreeSlot_t *s) {
    static unsigned calls;
    static c1ab14Clip_t copy[2];
    static unsigned char model[286],parts[2579];
    const c1ab14Clip_t *body;
    c1at14Input_t in={"xmodel/parachute_animrig","parachute_animrig1",NULL,model,parts,sizeof(model),sizeof(parts)};
    c1ad14Resource_t *full=NULL;
    c1ast14Bank_t bank={0};
    c1DObjBones_t normal={0};
    c1DObjBonePlan_t plan;
    c1ab14Accumulator_t compact[128];
    unsigned m,k,i,b,l,missing,rows=0,strict=0;
    unsigned char result[128]={0},saved[128];
    const unsigned pair[5][2]={{0,0},{1,3},{3,1},{3,3},{2,1}};
    const unsigned expect[5]={0,29,1,30,0};
    float maxerr=0;
    FILE *f;
    if(calls++)return;
    assert(s->pose&&s->pose->bank.bones==10&&s->pose->bank.count==1);
    body=s->pose->bank.clip[0];
    assert(body&&body->bones==30);
    for(i=0;i<30;i++)assert(s->pose->bank.map[0][i]==127);
    f=fopen("vfs/xmodel/parachute_animrig","rb");assert(f&&fread(model,1,sizeof(model),f)==sizeof(model));fclose(f);
    f=fopen("vfs/xmodelparts/parachute_animrig1","rb");assert(f&&fread(parts,1,sizeof(parts),f)==sizeof(parts));fclose(f);
    assert(C1AD14_Create(&in,1,&full));
    bank.bones=48;
    f=fopen("../samples.bin","rb");assert(f);
    for(m=0;m<10;m++){
        bank.count=m<5?1:2;
        for(l=0;l<bank.count;l++){
            unsigned mode=m<5?m:pair[m-5][l];
            copy[l]=*body;
            copy[l].packedBytes=0;
            bank.clip[l]=copy+l;
            for(i=0;i<30;i++)if(mode==3||(mode==1&&i!=1)||(mode==2&&i==1))
                sprintf(copy[l].bone[i].name,"missing_%u",i);
            assert(CDS_Map(&full->assembly->topology,copy+l,bank.map[l]));
            for(i=missing=0;i<30;i++)missing+=bank.map[l][i]==127;
            assert(missing==expect[mode]);
        }
        for(k=0;k<4;k++){
            c1ast14Node_t nodes[3]={{0,-1,-1,1,0},{1,0,0,1,0},{2,0,1,.75f,0}};
            float tape[24],row[16];
            assert(fread(tape,32,1+bank.count,f)==1+bank.count&&fread(row,64,1,f)==1);
            nodes[1].phase=tape[9];nodes[1].currentWeight=tape[14];
            if(bank.count==2){nodes[2].phase=tape[17];nodes[2].currentWeight=tape[22];}
            assert(C1DObjBonesReset(&normal,full,++rows));
            assert(C1DObjPlanBone(&normal,2,&plan)&&plan.count==2);
            if(C1AST14_SampleBones(&bank,nodes,1+bank.count,plan.lane,2,compact,128))strict++;
            assert(C1AST14_SampleBonesMode(&bank,nodes,1+bank.count,plan.lane,2,compact,128,1));
            assert(C1DObjBuildBones(&normal,&plan,compact));
            for(b=0;b<16;b++)if(b%4!=3){
                float err=(float)fabs(row[b]-normal.pose.matrix[2][b]);
                if(!(err<.00025f))fprintf(stderr,"row %u component %u delta %g\n",rows,b,err);
                assert(err<.00025f);
                if(err>maxerr)maxerr=err;
            }
        }
    }
    assert(fgetc(f)==EOF&&strict==12);fclose(f);
    {
        c1ast14Node_t nodes[2]={{0,-1,-1,1,0},{1,0,0,1,.5f}};
        bank.map[0][1]=128;
        assert(!C1AST14_SampleBonesMode(&bank,nodes,2,plan.lane,2,compact,128,1));
        bank.map[0][1]=bank.map[0][0];
        assert(!C1AST14_SampleBonesMode(&bank,nodes,2,plan.lane,2,compact,128,1));
    }
    copy[0]=*body;
    strcpy(copy[0].bone[29].name,body->bone[1].name);
    assert(CDS_Map(&full->assembly->topology,copy,result)&&result[1]==127&&result[29]==2);
    strcpy(full->assembly->part[0].skeleton.boneName[1],full->assembly->part[0].skeleton.boneName[2]);
    assert(CDS_Map(&full->assembly->topology,copy,result)&&result[1]==127&&result[29]==1);
    memcpy(saved,result,sizeof(saved));
    memset(copy[0].bone[0].name,'A',128);
    assert(!CDS_Map(&full->assembly->topology,copy,result)&&!memcmp(saved,result,128));
    copy[0].bone[0].name[0]=0;
    assert(!CDS_Map(&full->assembly->topology,copy,result)&&!memcmp(saved,result,128));
    copy[0].bone[0].name[0]=(char)128;
    assert(!CDS_Map(&full->assembly->topology,copy,result)&&!memcmp(saved,result,128));
    C1AD14_Free(full);
    printf("mapping rows=%u strict=%u absent=30 maxerr=%.9g\n",rows,strict,maxerr);
}
