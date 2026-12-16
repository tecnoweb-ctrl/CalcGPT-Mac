#ifndef CGPTSTAT_SHORTCUTS_H
#define CGPTSTAT_SHORTCUTS_H
#include "protocol.h"
typedef struct {
    const char *label;
    const char *prompt;
    bool numbers;
} shortcut_t;
typedef struct {
    const char *label;
    const shortcut_t *items;
    size_t count;
} shortcut_group_t;
extern const shortcut_group_t shortcut_groups[];
extern const size_t shortcut_group_count;
bool insert_prompt(char text[MAX_PROMPT+1], size_t *len, size_t *cursor, const char *piece);
bool erase_before(char text[MAX_PROMPT+1], size_t *len, size_t *cursor);
#endif
