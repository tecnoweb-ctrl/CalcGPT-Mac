#include "protocol.h"
#include <string.h>

void parser_reset(parser_t *p) {
    p->used = 0;
    p->dropping = false;
    p->line[0] = '\0';
}
frame_type_t parser_byte(parser_t *p, unsigned char b, char answer[MAX_ANSWER+1]) {
    if (b != '\n') {
        if (b == '\r') return NO_FRAME;
        if (p->dropping) return NO_FRAME;
        if (b < 32 || b > 126 || p->used >= sizeof(p->line)-1) {
            p->dropping = true;
            return NO_FRAME;
        }
        p->line[p->used++] = (char)b;
        return NO_FRAME;
    }
    frame_type_t type = BAD_FRAME;
    if (!p->dropping) {
        p->line[p->used] = '\0';
        if (p->used == 1 && p->line[0] == 'R') type = READY_FRAME;
        else if (p->used >= 2 && p->line[1] == ':' &&
                 (p->line[0] == 'A' || p->line[0] == 'E')) {
            size_t count = p->used - 2;
            if (count <= MAX_ANSWER) {
                memcpy(answer, p->line+2, count);
                answer[count] = '\0';
                type = p->line[0] == 'A' ? ANSWER_FRAME : ERROR_FRAME;
            }
        }
    }
    parser_reset(p);
    return type;
}
