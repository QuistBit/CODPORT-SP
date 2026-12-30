/* SPDX-License-Identifier: GPL-3.0-or-later */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
int main(int argc,char **argv) {
 HMODULE m;int (*probe)(void);int r;if(argc!=2)return 2;
 m=LoadLibraryA(argv[1]);if(!m){fprintf(stderr,"LoadLibrary error %lu\n",GetLastError());return 3;}
 probe=(int(*)(void))GetProcAddress(m,"C1EventProbe");if(!probe)return 4;
 r=probe();FreeLibrary(m);return r;
}
