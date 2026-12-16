/* Original calculator-side client for a documented USB CDC transport.
   Requires CE C libraries. No network or credentials on the calculator. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <ti/getcsc.h>
#include <ti/screen.h>
#include <usbdrvce.h>
#include <srldrvce.h>
#include "protocol.h"
#include "shortcuts.h"

static srl_device_t serial;
static uint8_t serial_buf[512];
static usb_device_t pending_device;
static bool linked, ready, waiting, have_answer, alpha = true;
static bool dirty = true;
static char question[MAX_PROMPT+1], answer[MAX_ANSWER+1];
static size_t qlen, cursor, page;
static unsigned menu_stage;
static size_t menu_group, menu_pick;
static bool full_warning;
#define MENU_ROWS 7
static parser_t parser;
static char outgoing[MAX_PROMPT+4];
static size_t tx_len, tx_pos;

static void queue(const char *line) {
    if (tx_pos < tx_len) return;
    size_t n = strlen(line);
    if (n >= sizeof outgoing) return;
    memcpy(outgoing, line, n);
    tx_len = n; tx_pos = 0;
}

static void reset_link(void) {
    linked = ready = waiting = false;
    pending_device = NULL;
    tx_len = tx_pos = 0;
    parser_reset(&parser);
    dirty = true;
}

static usb_error_t event_handler(usb_event_t event, void *data, usb_callback_data_t *cb) {
    usb_error_t err = srl_UsbEventCallback(event, data, cb);
    if (err != USB_SUCCESS) return err;
    if (event == USB_HOST_CONFIGURE_EVENT && !linked) {
        pending_device = usb_FindDevice(NULL, NULL, USB_SKIP_HUBS);
    } else if (event == USB_DEVICE_DISCONNECTED_EVENT) {
        if (linked && data == serial.dev) {
            srl_Close(&serial);
            reset_link();
        } else if (data == pending_device) pending_device = NULL;
    }
    return USB_SUCCESS;
}

static void put_at(unsigned row, const char *s) {
    os_SetCursorPos(row, 0);
    os_PutStrFull(s);
}
static void render_text(const char *s, size_t offset) {
    char line[DISPLAY_COLS+1];
    size_t n = strlen(s);
    for (unsigned row=0; row<DISPLAY_ROWS && offset<n; row++) {
        size_t count = n-offset;
        if (count>DISPLAY_COLS) count=DISPLAY_COLS;
        memcpy(line,s+offset,count); line[count]='\0';
        put_at(row+1,line);
        offset+=count;
    }
}
static size_t menu_count(void) {
    return menu_stage==1 ? shortcut_group_count : shortcut_groups[menu_group].count;
}
static void render_menu(void) {
    size_t start=(menu_pick/MENU_ROWS)*MENU_ROWS;
    size_t count=menu_count();
    char line[DISPLAY_COLS+1];
    if(menu_stage==1) put_at(0,"STATS SHORTCUTS");
    else put_at(0,shortcut_groups[menu_group].label);
    for(size_t i=start;i<count && i<start+MENU_ROWS;i++) {
        const char *label=menu_stage==1?shortcut_groups[i].label:shortcut_groups[menu_group].items[i].label;
        snprintf(line,sizeof line,"%c%u %.20s",i==menu_pick?'>':' ',(unsigned)(i-start+1),label);
        put_at((unsigned)(i-start+1),line);
    }
    put_at(8,"MODE back / ENTER");
}
static void render_prompt(void) {
    char display[MAX_PROMPT+2];
    size_t offset=cursor>=PAGE_CHARS?((cursor-PAGE_CHARS)/DISPLAY_COLS+1)*DISPLAY_COLS:0;
    memcpy(display,question,cursor);
    display[cursor]='|'; /* visible caret only, never sent */
    memcpy(display+cursor+1,question+cursor,qlen-cursor+1);
    put_at(0,alpha?"Question ABC | 2ND menu":"Question 123 | 2ND menu");
    render_text(display,offset);
    put_at(8,full_warning?"Prompt full; DEL first":"ENTER send / DEL edit");
}
static void render(void) {
    os_ClrHome();
    if (!linked) {
        put_at(0,"CGPTSTAT - USB");
        put_at(2,"Connect Mac data cable");
        put_at(4,"Start bridge on Mac");
        put_at(8,"CLEAR: exit");
    } else if (!ready) {
        put_at(0,"USB connected");
        put_at(2,"Run start.command");
        put_at(8,"CLEAR: exit");
    } else if (waiting) {
        put_at(0,"Waiting for Mac...");
        put_at(2,"Stay connected.");
        put_at(8,"CLEAR: exit");
    } else if (have_answer) {
        char heading[32];
        unsigned last = (unsigned)((strlen(answer)+PAGE_CHARS-1)/PAGE_CHARS);
        if (!last) last = 1;
        snprintf(heading,sizeof heading,"Answer %u/%u",(unsigned)page+1,last);
        put_at(0,heading);
        render_text(answer,page*PAGE_CHARS);
        put_at(8,"UP/DOWN | 2ND: new");
    } else if(menu_stage) {
        render_menu();
    } else {
        render_prompt();
    }
    dirty = false;
}

static char keychar(sk_key_t k) {
    /* Direct punctuation keys work in both modes. */
    switch(k) {
        case sk_Yequ: return '<'; case sk_Window: return '>';
        case sk_Zoom: return '|'; case sk_Trace: return ' ';
        case sk_Graph: return ':'; default: break;
    }
    if (alpha) {
        switch(k) {
            case sk_Math: return 'A'; case sk_Apps: return 'B'; case sk_Prgm: return 'C';
            case sk_Recip: return 'D'; case sk_Sin: return 'E'; case sk_Cos: return 'F';
            case sk_Tan: return 'G'; case sk_Power: return 'H'; case sk_Square: return 'I';
            case sk_Comma: return 'J'; case sk_LParen: return 'K'; case sk_RParen: return 'L';
            case sk_Div: return 'M'; case sk_Log: return 'N'; case sk_7: return 'O';
            case sk_8: return 'P'; case sk_9: return 'Q'; case sk_Mul: return 'R';
            case sk_Ln: return 'S'; case sk_4: return 'T'; case sk_5: return 'U';
            case sk_6: return 'V'; case sk_Sub: return 'W'; case sk_Store: return 'X';
            case sk_1: return 'Y'; case sk_2: return 'Z'; case sk_0: return ' ';
            case sk_DecPnt: return ':'; case sk_Chs: return '?'; default: return 0;
        }
    }
    switch(k) {
        case sk_0: return '0'; case sk_1: return '1'; case sk_2: return '2';
        case sk_3: return '3'; case sk_4: return '4'; case sk_5: return '5';
        case sk_6: return '6'; case sk_7: return '7'; case sk_8: return '8';
        case sk_9: return '9'; case sk_Add: return '+'; case sk_Sub: return '-';
        case sk_Mul: return '*'; case sk_Div: return '/'; case sk_Power: return '^';
        case sk_LParen: return '('; case sk_RParen: return ')'; case sk_Comma: return ',';
        case sk_DecPnt: return '.'; case sk_Chs: return '-'; case sk_Store: return '=';
        default: return 0;
    }
}

static unsigned menu_digit(sk_key_t k) {
    switch(k) {
        case sk_1:return 1; case sk_2:return 2; case sk_3:return 3;
        case sk_4:return 4; case sk_5:return 5; case sk_6:return 6; case sk_7:return 7;
        default:return 0;
    }
}
static void choose_menu(void) {
    if(menu_stage==1) {
        menu_group=menu_pick; menu_stage=2; menu_pick=0;
    } else {
        const shortcut_t *item=&shortcut_groups[menu_group].items[menu_pick];
        if (insert_prompt(question,&qlen,&cursor,item->prompt)) {
            alpha=!item->numbers; full_warning=false;
        } else full_warning=true;
        menu_stage=0;
    }
}
static void handle_menu(sk_key_t k) {
    size_t count=menu_count(), start=(menu_pick/MENU_ROWS)*MENU_ROWS;
    unsigned digit=menu_digit(k);
    if(k==sk_Mode || k==sk_2nd) {
        if(menu_stage==2) { menu_stage=1; menu_pick=menu_group; }
        else menu_stage=0;
    } else if(k==sk_Up) menu_pick=menu_pick?menu_pick-1:count-1;
    else if(k==sk_Down) menu_pick=(menu_pick+1)%count;
    else if(k==sk_Left && start>=MENU_ROWS) menu_pick=start-MENU_ROWS;
    else if(k==sk_Right && start+MENU_ROWS<count) menu_pick=start+MENU_ROWS;
    else if(k==sk_Enter) choose_menu();
    else if(digit && start+digit-1<count) {
        menu_pick=start+digit-1; choose_menu();
    }
    dirty=true;
}
static void handle_frame(frame_type_t t) {
    if (t == READY_FRAME) {
        ready = true;
        if (waiting) {
            waiting = false; have_answer = true; page = 0; menu_stage = 0;
            strcpy(answer,"Mac reconnected. Send your question again.");
        }
    }
    else if (t == ANSWER_FRAME || t == ERROR_FRAME) {
        waiting = false; have_answer = true; page=0; menu_stage=0;
    } else if (t == BAD_FRAME) {
        waiting = false; have_answer = true; page=0; menu_stage=0;
        strcpy(answer,"Invalid USB response. Reconnect or retry.");
    } else return;
    dirty = true;
}
static void handle_key(sk_key_t k) {
    if (!ready || waiting) return;
    if (have_answer) {
        if (k == sk_Up && page>0) page--;
        else if (k == sk_Down && (page+1)*PAGE_CHARS<strlen(answer)) page++;
        else if (k==sk_2nd || k==sk_Enter) {
            have_answer=false; qlen=cursor=0; question[0]='\0'; alpha=true; menu_stage=0; full_warning=false;
        } else return;
        dirty=true; return;
    }
    if(menu_stage) {handle_menu(k); return;}
    full_warning=false;
    if (k==sk_2nd) {menu_stage=1; menu_pick=0;}
    else if (k==sk_Alpha) alpha=!alpha;
    else if (k==sk_Left && cursor>0) cursor--;
    else if (k==sk_Right && cursor<qlen) cursor++;
    else if (k==sk_Del) erase_before(question,&qlen,&cursor);
    else if (k==sk_Enter && qlen && tx_pos>=tx_len) {
        outgoing[0]='Q'; outgoing[1]=':';
        memcpy(outgoing+2,question,qlen);
        outgoing[qlen+2]='\n';
        tx_len=qlen+3; tx_pos=0; waiting=true;
    } else {
        char c=keychar(k);
        if(c) {
            char piece[2]={c,'\0'};
            if(!insert_prompt(question,&qlen,&cursor,piece)) full_warning=true;
        }
    }
    dirty=true;
}
int main(void) {
    parser_reset(&parser);
    os_FontSelect(os_SmallFont);
    usb_error_t result=usb_Init(event_handler,NULL,srl_GetCDCStandardDescriptors(),USB_DEFAULT_INIT_FLAGS);
    if(result!=USB_SUCCESS) {
        os_ClrHome(); put_at(0,"USB init failed"); put_at(2,"Press CLEAR");
        while(os_GetCSC()!=sk_Clear) {}
        usb_Cleanup(); return 1;
    }
    while (true) {
        usb_HandleEvents();
        if (pending_device && !linked) {
            usb_device_t dev=pending_device;
            pending_device=NULL;
            if (srl_Open(&serial,dev,serial_buf,sizeof serial_buf,SRL_INTERFACE_ANY,9600)==SRL_SUCCESS) {
                linked=true; ready=false; queue("H\n"); dirty=true;
            }
        }
        if (linked) {
            unsigned char bytes[64];
            int n=srl_Read(&serial,bytes,sizeof bytes);
            if (n<0) { srl_Close(&serial); reset_link(); }
            else {
                for (int i=0;i<n;i++) handle_frame(parser_byte(&parser,bytes[i],answer));
                if(tx_pos<tx_len) {
                    int written=srl_Write(&serial,outgoing+tx_pos,tx_len-tx_pos);
                    if(written<0) { srl_Close(&serial); reset_link(); }
                    else tx_pos+=(size_t)written;
                }
            }
        }
        sk_key_t key=os_GetCSC();
        if(key==sk_Clear) break;
        if(key) handle_key(key);
        if(dirty) render();
    }
    if(linked) srl_Close(&serial);
    usb_Cleanup();
    os_ClrHome();
    return 0;
}
