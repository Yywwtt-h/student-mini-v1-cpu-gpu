// SPDX-License-Identifier: Apache-2.0
// Interactive native Nano chat session for the VexRiscv RTL target.
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <generated/mem.h>
#include <generated/csr.h>
#include "init.h"
#include "student_mini_native_nano.h"
#include "student_mini_native_image.h"

static uint64_t counter(unsigned instructions) {
    uint32_t hi,lo,again;
    do {
        if(instructions) {
            __asm__ volatile("csrr %0, minstreth":"=r"(hi));
            __asm__ volatile("csrr %0, minstret":"=r"(lo));
            __asm__ volatile("csrr %0, minstreth":"=r"(again));
        } else {
            __asm__ volatile("csrr %0, mcycleh":"=r"(hi));
            __asm__ volatile("csrr %0, mcycle":"=r"(lo));
            __asm__ volatile("csrr %0, mcycleh":"=r"(again));
        }
    } while(hi!=again);
    return ((uint64_t)hi<<32)|lo;
}
static void print64(uint64_t n) { printf("%lu:%lu",(unsigned long)(n>>32),(unsigned long)n); }
typedef struct { uint64_t start, step[12], op_cycles[3]; } timings;
static void step_done(void *user,unsigned step,uint32_t token) {
    (void)token;
    timings *t=user;
    t->step[step]=counter(0)-t->start;
}
static int attention(void *user,unsigned prefill,unsigned rows,unsigned length,
    const int8_t *q,const int8_t *k,const int8_t *iq,const int8_t *ik,
    float ss,float is,float vs,uint16_t *out) {
    uint64_t begin=counter(0);
    int code=mini_native_scalar_attention(0,prefill,rows,length,q,k,iq,ik,ss,is,vs,out);
    ((timings *)user)->op_cycles[prefill?0:1]+=counter(0)-begin;
    return code;
}
static int expert(void *user,unsigned id,const int8_t *x,float s,const mini_native_model *m,uint16_t *out) {
    uint64_t begin=counter(0);
    int code=mini_native_scalar_expert(0,id,x,s,m,out);
    ((timings *)user)->op_cycles[2]+=counter(0)-begin;
    return code;
}

#define TENSOR_MAP(X) \
 X(EMBEDDING,EMBEDDING) X(LM_HEAD,LM_HEAD) X(FINAL_NORM,FINAL_NORM) \
 X(ATTN_NORM,ATTENTION_NORM) X(MOE_NORM,MOE_NORM) \
 X(Q_NOPE,ATTENTION_Q_NOPE) X(Q_PE,ATTENTION_Q_PE) X(INDEX_Q,ATTENTION_INDEX_Q) \
 X(CKV,ATTENTION_CKV) X(KPE,ATTENTION_KPE) X(INDEX_K,ATTENTION_INDEX_K) \
 X(ATTN_OUT,ATTENTION_OUT) X(ROUTER,ROUTER) X(GATE,GATE) X(UP,UP) X(DOWN,DOWN) \
 X(SHARED_GATE,SHARED_GATE) X(SHARED_UP,SHARED_UP) X(SHARED_DOWN,SHARED_DOWN)

static const uint32_t *tokenizer_offsets(const uint8_t *image) {
    return (const uint32_t *)(image+COURSE_NANO_SEGMENT_TOKENIZER_OFFSETS_U32_OFFSET);
}
static const uint8_t *tokenizer_bytes(const uint8_t *image) {
    return image+COURSE_NANO_SEGMENT_TOKENIZER_BYTES_OFFSET;
}
/* The model tokenizer is a character vocabulary.  Match one complete UTF-8
 * codepoint against the frozen token bytes; unknown codepoints become UNK. */
static uint32_t token_for_utf8(const uint8_t *image,const uint8_t *p,unsigned n) {
    const uint32_t *offsets=tokenizer_offsets(image);
    const uint8_t *bytes=tokenizer_bytes(image);
    for(unsigned token=6;token<256;++token) {
        unsigned begin=offsets[token], end=offsets[token+1];
        if(end-begin==n && memcmp(bytes+begin,p,n)==0) return token;
    }
    return (uint32_t)COURSE_NANO_TOKEN_UNK;
}
static unsigned utf8_length(const uint8_t *p,unsigned remaining) {
    if(!remaining) return 0;
    if(p[0]<0x80u) return 1;
    if((p[0]&0xe0u)==0xc0u && remaining>=2) return 2;
    if((p[0]&0xf0u)==0xe0u && remaining>=3) return 3;
    if((p[0]&0xf8u)==0xf0u && remaining>=4) return 4;
    return 1;
}
static int build_prompt(const uint8_t *image,const uint8_t *text,unsigned length,
    uint32_t *prompt,unsigned *count) {
    unsigned n=0;
    prompt[n++]=(uint32_t)COURSE_NANO_TOKEN_BOS;
    prompt[n++]=(uint32_t)COURSE_NANO_TOKEN_USER;
    for(unsigned i=0;i<length;) {
        unsigned width=utf8_length(text+i,length-i);
        if(!width || n>=20u) return -1;
        prompt[n++]=token_for_utf8(image,text+i,width);
        i+=width;
    }
    prompt[n++]=(uint32_t)COURSE_NANO_TOKEN_ASSISTANT;
    *count=n;
    return 0;
}
static void print_token_text(const uint8_t *image,uint32_t token) {
    const uint32_t *offsets=tokenizer_offsets(image);
    const uint8_t *bytes=tokenizer_bytes(image);
    unsigned begin=offsets[token], end=offsets[token+1];
    for(unsigned i=begin;i<end;++i) putchar(bytes[i]);
}
static unsigned read_line(char *buffer,unsigned capacity) {
    unsigned length=0;
    for(;;) {
        int value=getchar();
        if(value<0) continue;
        if(value=='\r' || value=='\n') { putchar('\n'); break; }
        if(value==8 || value==127) {
            if(length) { --length; printf("\b \b"); }
            continue;
        }
        if(length+1u>=capacity) {
            printf("\nSTUDENT_CHAT_ERROR line_too_long\n");
            while((value=getchar())>=0 && value!='\r' && value!='\n') { }
            length=0;
            break;
        }
        buffer[length++]=(char)value;
        putchar(value);
    }
    buffer[length]=0;
    return length;
}
static void chat_once(const uint8_t *image,const mini_native_model *model,
    mini_native_result *result,const mini_native_backend *backend,
    const uint8_t *question,unsigned length) {
    uint32_t prompt[32];
    unsigned count=0;
    if(build_prompt(image,question,length,prompt,&count)) {
        printf("STUDENT_CHAT_ERROR prompt_too_long\n");
        return;
    }
    timings timer={0};
    mini_native_backend local=*backend;
    local.user=&timer;
    printf("STUDENT_CHAT_BEGIN prompt_tokens=%u\n",count);
    cpu_traffic_reset_write(1);cpu_traffic_reset_write(0);
    uint64_t inst=counter(1);
    timer.start=counter(0);
    int status=mini_native_generate(model,prompt,count,&local,result);
    uint64_t cycles=counter(0)-timer.start,instructions=counter(1)-inst;
    cpu_traffic_capture_write(1);cpu_traffic_capture_write(0);
    uint64_t ibus=cpu_traffic_ibus_bytes_read(),dbus=cpu_traffic_dbus_bytes_read(),dma=cpu_traffic_dma_bytes_read();
    printf("STUDENT_CHAT_STATUS status=%d count=%u cycles=",status,result->count);print64(cycles);
    printf(" instructions=");print64(instructions);
    printf(" ibus_bytes=");print64(ibus);printf(" dbus_bytes=");print64(dbus);printf(" dma_bytes=");print64(dma);printf("\n");
    if(status || result->count>12) {
        printf("STUDENT_CHAT_DONE count=0\n");
        return;
    }
    for(unsigned step=0;step<result->count;++step) {
        printf("STUDENT_CHAT_TOKEN step=%u token=%lu\n",step,(unsigned long)result->tokens[step]);
    }
    printf("STUDENT_CHAT_TEXT ");
    for(unsigned step=0;step<result->count;++step) {
        uint32_t token=result->tokens[step];
        if(token==COURSE_NANO_TOKEN_EOS) break;
        print_token_text(image,token);
    }
    printf("\n");
    printf("STUDENT_CHAT_DONE count=%u p1=%u p2=%u p3=%u\n",result->count,
        result->p1_calls,result->p2_calls,result->p3_calls);
}

static void student_mini_native_session(void) {
    uint8_t *image=(uint8_t *)MAIN_RAM_BASE;
    mini_native_model model;
    const float *scales=(const float *)(image+COURSE_NANO_SEGMENT_SCALES_FP32_OFFSET);
#define LOAD(ID,NAME) model.weight[MINI_##ID]=(const int8_t *)(image+COURSE_NANO_SEGMENT_WEIGHT_##NAME##_OFFSET); model.scale[MINI_##ID]=scales[COURSE_NANO_SCALE_##NAME##_INDEX];
    TENSOR_MAP(LOAD)
#undef LOAD
    mini_native_result *result=(mini_native_result *)(image+COURSE_NANO_SEGMENT_OPERATOR_SCRATCH_OFFSET);
    mini_native_backend backend={0,attention,expert,step_done};
    char line[160];
    printf("STUDENT_CHAT_READY\n");
    for(;;) {
        printf("student-mini> ");
        unsigned length=read_line(line,sizeof(line));
        if(!length) continue;
        if(!strcmp(line,"quit") || !strcmp(line,"exit")) break;
        chat_once(image,&model,result,&backend,(const uint8_t *)line,length);
    }
    printf("STUDENT_NATIVE_CPU_COMPLETE count=0 p1=0 p2=0 p3=0\n");
}
define_init_func(student_mini_native_session);
