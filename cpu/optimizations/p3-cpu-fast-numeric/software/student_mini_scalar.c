// SPDX-License-Identifier: Apache-2.0
// Conservative, serial full-vector B0 with P3 fast-numeric cut.
// Host execution is preflight only.
#include "include/student_mini_scalar.h"
#include "include/operator_scalar.h"
#include <string.h>

static uint32_t word(const uint8_t *p, unsigned i) {
    p+=4*i;
    return (uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);
}
static float real(const uint8_t *p,unsigned i) {
    union {uint32_t u;float f;} v={.u=word(p,i)};
    return v.f;
}
static int valid_scale(float f) { return f>=0x1p-16f && f<=0x1p16f; }
static int64_t rne(int64_t n,int64_t d) {
    uint64_t m=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q=m/(uint64_t)d,r=m%(uint64_t)d;
    if (r*2u>(uint64_t)d || (r*2u==(uint64_t)d && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
/* Exact replacement for rne(n, 32768): the only fixed denominator used in the
 * online-softmax update/merge.  The B0 helper expands every call to the
 * 64-bit software divide/remainder pair (__udivdi3/__umoddi3 on RV32IM);
 * a power-of-two shift plus the same ties-to-even test is bit-identical. */
static int64_t rne_32768(int64_t n) {
    uint64_t m=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q=m>>15,r=m&32767u;
    if (r>16384u || (r==16384u && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}

/* P3 fast numeric cut (same exact algebra as the Native Nano cut):
 * decode the FP32 scale once per operator call, make the Q5.11 right shift a
 * direct shift+RNE (no 64-bit divide), and presaturate Q10.22 before the
 * 32-bit RV32M divide. */
typedef struct { uint32_t significand; int shift; } mini_q5_scale;
typedef struct { uint32_t significand; int shift; } mini_q22_scale;

static int mini_scale_decode(float scale, uint32_t *significand, int *exponent) {
    union { float f; uint32_t u; } bits = {.f=scale};
    uint32_t e=(bits.u >> 23) & 0xffu;
    if((bits.u >> 31) || !e || e == 0xffu ||
       scale < 0x1p-16f || scale > 0x1p16f) return -1;
    *significand=0x800000u | (bits.u & 0x7fffffu);
    *exponent=(int)e;
    return 0;
}
static int mini_q5_scale_init(float scale, mini_q5_scale *out) {
    int exponent;
    if(mini_scale_decode(scale,&out->significand,&exponent)) return -1;
    out->shift=exponent-139;
    return 0;
}
static int mini_q22_scale_init(float scale, mini_q22_scale *out) {
    int exponent;
    if(mini_scale_decode(scale,&out->significand,&exponent)) return -1;
    out->shift=128-exponent;
    return 0;
}
static int16_t mini_q5_round(int32_t value, const mini_q5_scale *scale) {
    if(!value) return 0;
    uint32_t magnitude=value<0 ? (uint32_t)(-(int64_t)value) : (uint32_t)value;
    uint64_t product=(uint64_t)magnitude*scale->significand;
    uint64_t rounded;
    if(scale->shift>=0) {
        rounded=product << scale->shift;
    } else {
        unsigned right=(unsigned)(-scale->shift);
        rounded=product >> right;
        uint64_t remainder=product & ((UINT64_C(1) << right) - 1u);
        uint64_t half=UINT64_C(1) << (right - 1u);
        if(remainder > half || (remainder == half && (rounded & 1u))) ++rounded;
    }
    if(value<0) return rounded>=32768u ? INT16_MIN : (int16_t)-(int32_t)rounded;
    return rounded>=32767u ? INT16_MAX : (int16_t)rounded;
}
static int8_t mini_q22_round(int64_t value, const mini_q22_scale *scale) {
    if(!value) return 0;
    int negative=value<0;
    uint64_t magnitude=negative ? (uint64_t)(-value) : (uint64_t)value;
    uint64_t numerator;
    if(scale->shift>=0) {
        if(magnitude > (UINT64_MAX >> scale->shift))
            return negative ? INT8_MIN : INT8_MAX;
        numerator=magnitude << scale->shift;
    } else {
        numerator=magnitude >> (-scale->shift);
    }
    uint64_t cap=(uint64_t)scale->significand*(negative ? 128u : 127u);
    if(numerator >= cap) return negative ? INT8_MIN : INT8_MAX;
    /* numerator < 128*significand < 2^31, so RV32M divu is exact here. */
    uint32_t n=(uint32_t)numerator, d=scale->significand;
    uint32_t quotient=n/d, remainder=n-quotient*d;
    if((uint32_t)(remainder*2u) > d ||
       ((uint32_t)(remainder*2u) == d && (quotient & 1u))) ++quotient;
    if(negative) return quotient>=128u ? INT8_MIN : (int8_t)-(int32_t)quotient;
    return quotient>127u ? INT8_MAX : (int8_t)quotient;
}
static inline uint16_t mini_bf16_rne(float value) {
    union { float f; uint32_t u; } bits = {.f=value};
    uint32_t upper=bits.u >> 16, lower=bits.u & 0xffffu;
    if(lower > 0x8000u || (lower == 0x8000u && (upper & 1u))) ++upper;
    return (uint16_t)upper;
}

typedef struct {int32_t max,sum;int64_t value[8];unsigned valid;} state;
static void update(state *s,int32_t score,const int8_t *v) {
    if (!s->valid) {
        s->valid=1;s->max=score;s->sum=32768;
        for(unsigned j=0;j<8;++j)s->value[j]=(int32_t)v[j]*32768;
        return;
    }
    int32_t m=s->max>score?s->max:score;
    int32_t a=course_exp_neg_q15(s->max-m),b=course_exp_neg_q15(score-m);
    s->sum=(int32_t)rne_32768((int64_t)s->sum*a)+b;
    for(unsigned j=0;j<8;++j)s->value[j]=rne_32768(s->value[j]*a)+(int32_t)v[j]*b;
    s->max=m;
}
static void merge(state *a,const state *b) {
    if(!b->valid)return;
    if(!a->valid){*a=*b;return;}
    int32_t m=a->max>b->max?a->max:b->max;
    int32_t x=course_exp_neg_q15(a->max-m),y=course_exp_neg_q15(b->max-m);
    a->sum=(int32_t)(rne_32768((int64_t)a->sum*x)+rne_32768((int64_t)b->sum*y));
    for(unsigned j=0;j<8;++j)a->value[j]=rne_32768(a->value[j]*x)+rne_32768(b->value[j]*y);
    a->max=m;
}
static int32_t dot(const int8_t *a,const int8_t *b,unsigned n) {
    int32_t sum=0;
    for(unsigned j=0;j<n;++j)sum+=(int32_t)a[j]*b[j];
    return sum;
}
void student_mini_execute(const uint8_t *p,student_mini_result *r) {
    memset(r,0,sizeof(*r));
    unsigned op=word(p,1),rows=word(p,4),n=word(p,5),k=word(p,6),splits=word(p,7);
    const int8_t *x=(const int8_t *)(p+128),*keys=x+32,*v=keys+96,*iq=v+64,*ik=iq+16;
    const int8_t *gate=ik+64,*up=gate+512,*down=up+512;
    if(word(p,0)!=0x31494e4d || op<1 || op>3){r->status=1;return;}
    if(op<3) {
        if(!rows || rows>2 || !n || n>8){r->status=2;return;}
        if((word(p,10)!=1 && word(p,10)!=4) || (op==1 && (!k || k>4)) ||
           (op==2 && splits!=1 && splits!=2 && splits!=4)){r->status=1;return;}
        if(op==2 && splits>n){r->status=2;return;}
        if(!valid_scale(real(p,21)) || !valid_scale(real(p,22))){r->status=4;return;}
    } else {
        if(!rows || rows>2 || word(p,8)!=16 || word(p,9)!=16){r->status=1;return;}
        for(unsigned i=0;i<rows;++i)if(word(p,14+i)>=2){r->status=1;return;}
        for(unsigned i=16;i<=20;++i)if(!valid_scale(real(p,i))){r->status=4;return;}
    }
    // Bus-fault injection belongs to the target adapter, never to this kernel.
    // 6 means unavailable witness, deliberately NOT the golden BUS_ERROR (5).
    if(word(p,12)&1u){r->status=6;return;}
    if(op<3) {
        mini_q5_scale score_scale;
        int score_fast=mini_q5_scale_init(real(p,21),&score_scale)==0;
        float value_scale=real(p,22);
        for(unsigned row=0;row<rows;++row) {
            unsigned visible=word(p,11)?n-rows+row+1:n;
            unsigned ids[8];int32_t scores[8];
            for(unsigned i=0;i<visible;++i){ids[i]=i;scores[i]=dot(iq+row*8,ik+i*8,8);}
            unsigned count=visible;
            if(op==1) {
                for(unsigned i=0;i<visible;++i)for(unsigned j=i+1;j<visible;++j)
                    if(scores[ids[j]]>scores[ids[i]] || (scores[ids[j]]==scores[ids[i]] && ids[j]<ids[i])) {
                        unsigned t=ids[i];ids[i]=ids[j];ids[j]=t;
                    }
                if(count>k)count=k;
                for(unsigned i=0;i<count;++i)r->selected[r->selected_count++]=(uint8_t)ids[i];
            }
            state total={0};
            unsigned chunk=op==1?count:(count+splits-1)/splits;
            for(unsigned start=0;start<count;start+=chunk) {
                state partial={0};
                for(unsigned i=start;i<start+chunk && i<count;++i) {
                    unsigned token=ids[i];int16_t score;
                    int32_t dot_score=dot(x+row*12,keys+token*12,12);
                    if(score_fast) score=mini_q5_round(dot_score,&score_scale);
                    else course_int32_scale_to_q5_11(dot_score,real(p,21),&score);
                    update(&partial,score,v+token*8);
                }
                merge(&total,&partial);
            }
            for(unsigned j=0;j<8;++j) {
                int64_t q=rne(total.value[j]*65536,total.sum);
                // Weighted average of INT8 values is in [-128,127]; its Q16
                // quotient fits INT32. Avoid an unavailable RV32 int64->float
                // helper without changing either rounding boundary.
                float scaled=((float)(int32_t)q/65536.0f)*value_scale;
                r->output[r->count++]=mini_bf16_rne(scaled);
            }
        }
    } else {
        mini_q5_scale gate_scale,up_scale;
        mini_q22_scale requant_scale;
        int fast=mini_q5_scale_init(real(p,16)*real(p,17),&gate_scale)==0 &&
                 mini_q5_scale_init(real(p,16)*real(p,18),&up_scale)==0 &&
                 mini_q22_scale_init(real(p,19),&requant_scale)==0;
        for(unsigned row=0;row<rows;++row) {
            unsigned expert=word(p,14+row);int8_t intermediate[16];
            for(unsigned j=0;j<16;++j) {
                int16_t g,u;
                const int8_t *xr=x+row*16,*gr=gate+expert*256+j*16,*ur=up+expert*256+j*16;
                if(fast) {
                    int32_t ga=0,ua=0;
                    for(unsigned col=0;col<16;++col) {
                        ga+=(int32_t)xr[col]*gr[col];
                        ua+=(int32_t)xr[col]*ur[col];
                    }
                    g=mini_q5_round(ga,&gate_scale);
                    u=mini_q5_round(ua,&up_scale);
                    intermediate[j]=mini_q22_round((int64_t)course_silu_q11(g)*u,&requant_scale);
                } else {
                    course_int32_scale_to_q5_11(dot(xr,gr,16),real(p,16)*real(p,17),&g);
                    course_int32_scale_to_q5_11(dot(xr,ur,16),real(p,16)*real(p,18),&u);
                    course_q22_requantize_int8((int64_t)course_silu_q11(g)*u,real(p,19),&intermediate[j]);
                }
            }
            float route=real(p,23+row),scale=(real(p,19)*real(p,20))*route;
            for(unsigned j=0;j<16;++j) {
                int32_t acc=dot(intermediate,down+expert*256+j*16,16);
                r->output[r->count++]=route==0.0f?0:mini_bf16_rne((float)acc*scale);
            }
        }
    }
    if(word(p,25)==1)r->primitive=(int32_t)rne((int32_t)word(p,26),word(p,27));
    if(word(p,25)==2){int32_t z=(int32_t)word(p,28);r->primitive=z<-128?-128:z>127?127:z;}
}
