
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
int main(int argc,char**argv){unsigned char *image;FILE*f;unsigned i,j;const unsigned slots[]={0x1331f8,0x133198,0x1331f4,0x1332d4,0x1331c8,0x1331b8,0x133200};const char*names[]={"GetCurrentProcessId","CreateFileA","CloseHandle","MessageBoxA","ReadFile","WriteFile","DeleteFileA"};HMODULE k=GetModuleHandleA("kernel32.dll"),u=LoadLibraryA("user32.dll");if(argc!=2||!k||!u)return 2;f=fopen(argv[1],"rb");image=HeapAlloc(GetProcessHeap(),0,21393408);if(!f||!image||fread(image,1,21393408,f)!=21393408)return 3;fclose(f);puts("[");for(i=0;i<7;i++){unsigned v=*(unsigned*)(image+slots[i]);const char*match="UNRESOLVED";for(j=0;j<7;j++){FARPROC p=GetProcAddress(j==3?u:k,names[j]);if((uintptr_t)p==v)match=names[j];}printf("%s{\"slot\":\"0x%x\",\"same_boot_export_match\":\"%s\"}",i?",\n":"",slots[i]+0x400000,match);}puts("\n]");return 0;}
