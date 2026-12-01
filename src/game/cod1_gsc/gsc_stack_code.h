/* Process-local bytecode. Every instruction starts on a 32-bit word. The
 * operand is a bound descriptor index, immediate, or absolute word offset.
 * Literals and native bindings borrow the immutable, linked GscProgram. */
#ifndef GSC_STACK_CODE_H
#define GSC_STACK_CODE_H

#include <stdint.h>

enum {
    SB_STMT, SB_ATOM, SB_UNARY, SB_BINARY, SB_INDEX, SB_FIELD, SB_VECTOR,
    SB_CALL_EXPR, SB_CALL_STMT, SB_SET, SB_WAIT, SB_EVENT, SB_JUMP, SB_JZ,
    SB_AND, SB_OR, SB_RETURN, SB_DUP, SB_ONE, SB_MUTATE, SB_STORE,
    SB_SWITCH, SB_PATH_KEY, SB_STORE_PATH, SB_PUT, SB_LOCAL, SB_SET_LOCAL,
    SB_STRING, SB_ISTRING
};
#define SB_LOCAL_MISSING 0xffffff
#define SB_OP(word) ((int)((word) & 255u))
#define SB_ARG(word) ((int)((word) >> 8))

/* Names point into the immutable linked IR. Formals are first, in declaration
 * order. A key exists without requiring a live physical variable. */
typedef struct {
    const char **names;
    int count, capacity;
    unsigned special_formals;
} StackLocalLayout;

typedef struct {
    uint32_t *words;
    int count, capacity;
    int *entry;
    StackLocalLayout *locals;
    int function_count;
} StackProgram;

#endif
