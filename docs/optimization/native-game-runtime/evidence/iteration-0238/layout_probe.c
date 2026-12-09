/* Diagnostic only: types come from the complete active production VM. */
#include <stddef.h>
#include "gsc_fixture.c"
void G_Printf(const char *format, ...) {
    va_list args;
    va_start(args,format);
    vfprintf(stderr,format,args);
    va_end(args);
}
int main(void) {
    printf("{\"pointer\":%zu,\"Value\":%zu,\"StackValue\":%zu,"
           "\"string\":%zu,\"Local\":%zu,\"Frame\":%zu,"
           "\"StackFrame\":%zu,\"StackTask\":%zu,\"MAX_PARAMS\":%d,"
           "\"maximum_host_argv_bytes\":%zu,\"zero_arity_host_argv_bytes\":%zu,"
           "\"Value_string_offset\":%zu,\"Value_object_token_offset\":%zu}\n",
           sizeof(void *),sizeof(Value),sizeof(StackValue),sizeof(((Value *)0)->str),
           sizeof(Local),sizeof(Frame),sizeof(StackFrame),sizeof(StackTask),MAX_PARAMS,
           sizeof(Value)*MAX_PARAMS,sizeof(Value),offsetof(Value,str),offsetof(Value,object_token));
    return sizeof(void *)!=4 || sizeof(Value)!=280 || sizeof(StackValue)!=32;
}
