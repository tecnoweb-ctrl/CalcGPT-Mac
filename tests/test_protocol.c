#include "../calculator/src/protocol.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static frame_type_t feed(parser_t *parser, const char *s, char *answer) {
    frame_type_t result=NO_FRAME;
    while(*s) {
        frame_type_t t=parser_byte(parser,(unsigned char)*s++,answer);
        if(t!=NO_FRAME) result=t;
    }
    return result;
}
int main(void) {
    parser_t p;
    char answer[MAX_ANSWER+1];
    parser_reset(&p);
    assert(feed(&p,"R\n",answer)==READY_FRAME);
    assert(feed(&p,"A:Hello ",answer)==NO_FRAME);
    assert(feed(&p,"world\n",answer)==ANSWER_FRAME);
    assert(strcmp(answer,"Hello world")==0);
    assert(feed(&p,"E:Oops\n",answer)==ERROR_FRAME);
    assert(strcmp(answer,"Oops")==0);
    assert(feed(&p,"A:",answer)==NO_FRAME);
    for(int i=0;i<MAX_ANSWER;i++) assert(parser_byte(&p,'x',answer)==NO_FRAME);
    assert(parser_byte(&p,'\n',answer)==ANSWER_FRAME);
    assert(strlen(answer)==MAX_ANSWER);
    assert(feed(&p,"A:",answer)==NO_FRAME);
    for(int i=0;i<MAX_ANSWER+1;i++) parser_byte(&p,'x',answer);
    assert(parser_byte(&p,'\n',answer)==BAD_FRAME);
    assert(feed(&p,"A:Recovered\n",answer)==ANSWER_FRAME);
    assert(strcmp(answer,"Recovered")==0);
    assert(feed(&p,"Garbage\n",answer)==BAD_FRAME);
    assert(feed(&p,"A:100% OK\n",answer)==ANSWER_FRAME);
    assert(strcmp(answer,"100% OK")==0);
    puts("C protocol tests passed.");
}
