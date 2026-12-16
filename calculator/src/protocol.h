#ifndef CGPTMAC_PROTOCOL_H
#define CGPTMAC_PROTOCOL_H
#include <stdbool.h>
#include <stddef.h>
#define MAX_PROMPT 240
#define MAX_ANSWER 1440
#define DISPLAY_COLS 24
#define DISPLAY_ROWS 7
#define PAGE_CHARS (DISPLAY_COLS * DISPLAY_ROWS)
typedef struct {
    char line[MAX_ANSWER + 3];
    size_t used;
    bool dropping;
} parser_t;
typedef enum { NO_FRAME, READY_FRAME, ANSWER_FRAME, ERROR_FRAME, BAD_FRAME } frame_type_t;
void parser_reset(parser_t *p);
frame_type_t parser_byte(parser_t *p, unsigned char b, char answer[MAX_ANSWER+1]);
#endif
