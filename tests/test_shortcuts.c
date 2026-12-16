#include <assert.h>
#define main firmware_main
#include "../calculator/src/main.c"
#undef main
/* Mock TI platform only. Test the real editor/menu logic, not USB hardware. */
void os_FontSelect(void *p) {(void)p;}
void os_SetCursorPos(uint8_t r,uint8_t c) {assert(r<=8); (void)c;}
void os_ClrHome(void) {}
void os_PutStrFull(const char *s) {assert(s && strlen(s)<=32);}
sk_key_t os_GetCSC(void) {return sk_Clear;}
usb_error_t usb_Init(usb_error_t (*a)(usb_event_t,void*,usb_callback_data_t*),void*b,const void*c,int d) {(void)a;(void)b;(void)c;(void)d;return USB_SUCCESS;}
usb_device_t usb_FindDevice(void*a,void*b,int c){(void)a;(void)b;(void)c;return NULL;}
void usb_HandleEvents(void){}
void usb_Cleanup(void){}
int srl_Open(srl_device_t*a,usb_device_t b,uint8_t*c,size_t d,int e,int f){(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;return SRL_SUCCESS;}
int srl_Write(srl_device_t*a,const void*b,size_t c){(void)a;(void)b;return (int)c;}
int srl_Read(srl_device_t*a,void*b,size_t c){(void)a;(void)b;(void)c;return 0;}
void srl_Close(srl_device_t*a){(void)a;}
usb_error_t srl_UsbEventCallback(usb_event_t a,void*b,usb_callback_data_t*c){(void)a;(void)b;(void)c;return USB_SUCCESS;}
const void *srl_GetCDCStandardDescriptors(void){return NULL;}

static void fresh(void) {
    linked=ready=true; waiting=have_answer=false;
    qlen=cursor=page=menu_pick=menu_group=0;
    menu_stage=0; question[0]='\0'; alpha=true; full_warning=false;
    tx_len=tx_pos=0;
}
static sk_key_t digit(unsigned d) {
    static const sk_key_t keys[]={0,sk_1,sk_2,sk_3,sk_4,sk_5,sk_6,sk_7};
    assert(d>=1 && d<=7);
    return keys[d];
}
int main(void) {
    size_t total=0;
    assert(shortcut_group_count==7);
    for(size_t g=0;g<shortcut_group_count;g++) {
        for(size_t i=0;i<shortcut_groups[g].count;i++) {
            fresh();
            handle_key(sk_2nd); assert(menu_stage==1); render();
            handle_key(digit((unsigned)g+1)); assert(menu_stage==2 && menu_group==g); render();
            for(size_t pg=0;pg<i/MENU_ROWS;pg++) { handle_key(sk_Right); render(); }
            handle_key(digit((unsigned)(i%MENU_ROWS)+1));
            assert(menu_stage==0);
            const shortcut_t *s=&shortcut_groups[g].items[i];
            assert(strcmp(question,s->prompt)==0);
            assert(qlen==cursor && alpha==!s->numbers);
            assert(strlen(s->label)<=20);
            render();
            total++;
        }
    }
    assert(total==62);
    /* Numeric entry with direct event symbols and original protocol. */
    fresh(); handle_key(sk_2nd); handle_key(sk_5); handle_key(sk_2);
    handle_key(sk_1); handle_key(sk_0); handle_key(sk_Comma); handle_key(sk_2);
    handle_key(sk_Comma); handle_key(sk_Window); handle_key(sk_Store);
    handle_key(sk_1); handle_key(sk_2);
    assert(strcmp(question,"NORMAL; MU,SD,EVENT: 10,2,>=12")==0);
    render(); handle_key(sk_Enter);
    assert(waiting && tx_len==strlen(question)+3);
    assert(memcmp(outgoing,"Q:",2)==0 && outgoing[tx_len-1]=='\n');
    /* A restarted Mac bridge must not leave the calculator waiting forever. */
    handle_frame(READY_FRAME);
    assert(!waiting && have_answer && strstr(answer,"reconnected"));
    /* Cursor insertion, deletion, back-navigation, and prompt limit. */
    fresh(); handle_key(sk_Alpha); handle_key(sk_1); handle_key(sk_3); handle_key(sk_Left);
    handle_key(sk_2); assert(strcmp(question,"123")==0);
    handle_key(sk_Del); assert(strcmp(question,"13")==0);
    handle_key(sk_2nd); handle_key(sk_1); handle_key(sk_Mode); assert(menu_stage==1);
    handle_key(sk_Mode); assert(menu_stage==0);
    fresh(); for(size_t i=0;i<MAX_PROMPT;i++) assert(insert_prompt(question,&qlen,&cursor,"A"));
    assert(!insert_prompt(question,&qlen,&cursor,"B"));
    assert(strlen(question)==MAX_PROMPT); render();
    assert(erase_before(question,&qlen,&cursor) && qlen==MAX_PROMPT-1);
    puts("All 62 statistics templates, navigation, rendering, editing, and framing passed.");
    return 0;
}
