#ifndef GSC_STACK_RUNTIME_H
#define GSC_STACK_RUNTIME_H

/* The shared Frame owns locals and self. This VM owns the return PC and the
 * operand-stack slice for each call. Sleeping tasks retain these two arrays. */
typedef struct {
    int pc, base, line;
    int wants_result;
} StackFrame;

typedef struct StackTask {
    StackValue *values;
    StackStrings *strings;
    int count, capacity;
    StackFrame frames[MAX_FRAMES];
} StackTask;

#endif
