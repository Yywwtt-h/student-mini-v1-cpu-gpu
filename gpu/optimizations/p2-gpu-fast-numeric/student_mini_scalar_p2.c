// SPDX-License-Identifier: Apache-2.0
// Conservative, serial full-vector B0. Host execution is preflight only.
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
typedef struct {int32_t max,sum;int64_t value[8];unsigned valid;} state;
static void update(state *s,int32_t score,const int8_t *v) {
    if (!s->valid) {
        s->valid=1;s->max=score;s->sum=32768;
        for(unsigned j=0;j<8;++j)s->value[j]=(int32_t)v[j]*32768;
        return;
    }
    int32_t m=s->max>score?s->max:score;
    int32_t a=course_exp_neg_q15(s->max-m),b=course_exp_neg_q15(score-m);
    s->sum=(int32_t)rne((int64_t)s->sum*a,32768)+b;
    for(unsigned j=0;j<8;++j)s->value[j]=rne(s->value[j]*a,32768)+(int32_t)v[j]*b;
    s->max=m;
}
static void merge(state *a,const state *b) {
    if(!b->valid)return;
    if(!a->valid){*a=*b;return;}
    int32_t m=a->max>b->max?a->max:b->max;
    int32_t x=course_exp_neg_q15(a->max-m),y=course_exp_neg_q15(b->max-m);
    a->sum=(int32_t)(rne((int64_t)a->sum*x,32768)+rne((int64_t)b->sum*y,32768));
    for(unsigned j=0;j<8;++j)a->value[j]=rne(a->value[j]*x,32768)+rne(b->value[j]*y,32768);
    a->max=m;
}
static int32_t dot(const int8_t *a,const int8_t *b,unsigned n) {
    int32_t sum=0;
    for(unsigned j=0;j<n;++j)sum+=(int32_t)a[j]*b[j];
    return sum;
}
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
/* GPU P3 fast-numeric path.  The device build runs P3 on the mapped Vortex
 * core with the generic B0 helpers noinline/optnone; decode the three P3
 * scales once and keep exact RNE/shift semantics.  Host/CPU code keeps the
 * original loop below. */
typedef struct { int32_t valid, exponent; uint32_t sig; } p3_fast_scale_t;
static p3_fast_scale_t p3_decode_scale(float scale) {
    p3_fast_scale_t s;
    uint32_t bits = gpu_float_bits(scale);
    if ((bits & 0x7f800000u) == 0x7f800000u || !(bits & 0x7fffffffu) ||
        scale < 0x1p-16f || scale > 0x1p16f) {
        s.valid = 0; s.exponent = 127; s.sig = 0x800000u; return s;
    }
    s.valid = 1; s.exponent = (int32_t)((bits >> 23) & 0xffu);
    s.sig = 0x800000u | (bits & 0x7fffffu);
    return s;
}
static int16_t p3_scale_to_q5_11(int32_t value, p3_fast_scale_t s) {
    if (!s.valid) return 0;
    uint32_t mag = gpu_signed_magnitude_i32(value);
    uint64_t scaled;
    if (s.sig == 0x800000u) {
        /* Power-of-two scale: float(2^(e-127)); Q5.11 net shift e-116. */
        int shift = s.exponent - 116;
        if (shift >= 0) {
            scaled = (uint64_t)mag << shift;
        } else {
            unsigned r = (unsigned)(-shift);
            uint32_t q = mag >> r;
            uint32_t rem = mag & ((1u << r) - 1u);
            uint32_t half = 1u << (r - 1u);
            if (rem > half || (rem == half && (q & 1u))) ++q;
            scaled = q;
        }
    } else {
        uint64_t product = (uint64_t)mag * (uint64_t)s.sig;
        int shift = s.exponent - 139;
        if (shift >= 0) {
            scaled = product << shift;
        } else {
            unsigned r = (unsigned)(-shift);
            uint64_t q = product >> r;
            uint64_t rem = product & ((UINT64_C(1) << r) - 1u);
            uint64_t half = UINT64_C(1) << (r - 1u);
            if (rem > half || (rem == half && (q & 1u))) ++q;
            scaled = q;
        }
    }
    if (value < 0) return scaled >= 32768u ? INT16_MIN : (int16_t)-(int32_t)scaled;
    return scaled >= 32767u ? INT16_MAX : (int16_t)scaled;
}
static int8_t p3_q22_requantize_int8(int64_t value_q22, p3_fast_scale_t s) {
    if (!s.valid) return 0;
    if (value_q22 < -INT64_C(140737488355328) ||
        value_q22 > INT64_C(140737488355327)) return 0;
    uint64_t magnitude = gpu_signed_magnitude_i64(value_q22);
    int shift = 128 - s.exponent;
    uint64_t numerator;
    if (shift >= 0) {
        if (magnitude > (UINT64_MAX >> shift)) return value_q22 < 0 ? INT8_MIN : INT8_MAX;
        numerator = magnitude << shift;
    } else {
        numerator = magnitude >> (unsigned)(-shift);
    }
    uint64_t d = (uint64_t)s.sig;
    if (numerator >= (d << 7)) return value_q22 < 0 ? INT8_MIN : INT8_MAX;
    /* numerator < 128*d < 2^31: power-of-two significand uses an exact
     * shift+RNE; other scales use one RV32M 32-bit divide instead of a
     * 64-bit software division/rounding helper. */
    uint32_t q;
    if (d == 0x800000u) {
        uint32_t n32 = (uint32_t)numerator;
        q = n32 >> 23;
        uint32_t rem = n32 & 0x7fffffu;
        if (rem > 0x400000u || (rem == 0x400000u && (q & 1u))) ++q;
    } else {
        uint32_t n32 = (uint32_t)numerator;
        uint32_t d32 = (uint32_t)d;
        q = n32 / d32;
        uint32_t rem = n32 - q * d32;
        if (2u * rem > d32 || (2u * rem == d32 && (q & 1u))) ++q;
    }
    if (value_q22 < 0) return q >= 128u ? INT8_MIN : (int8_t)-(int32_t)q;
    return q >= 127u ? INT8_MAX : (int8_t)q;
}
static int16_t p3_silu_q11(int32_t value_q5_11) {
    return course_gpu_silu_q11(value_q5_11);
}
/* GPU P2 fast-numeric helpers.  P2 uses the same noinline/optnone Q5.11 and
 * Q11->Q6 rounding chains as the baseline; keep exact RNE/saturation semantics
 * while replacing the device helper calls inside the P2 row loop. */
static int32_t p2_rne_shift15(int64_t n) {
    uint64_t m = n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q = m >> 15;
    uint32_t r = (uint32_t)(m & 0x7fffu);
    if (r > 0x4000u || (r == 0x4000u && (q & 1u))) ++q;
    return n < 0 ? -(int32_t)q : (int32_t)q;
}
static int32_t p2_exp_neg_q15(int32_t delta) {
    if (delta > 0) delta = 0;
    if (delta < -32768) delta = -32768;
    uint32_t mag = gpu_signed_magnitude_i32(delta);
    uint32_t q = mag >> 5;
    uint32_t rem = mag & 31u;
    if (rem > 16u || (rem == 16u && (q & 1u))) ++q;
    int32_t idx = delta < 0 ? -(int32_t)q : (int32_t)q;
    return (int32_t)gpu_exp_lut_device[idx + 1024];
}
static void p2_update(state *s,int32_t score,const int8_t *v) {
    if (!s->valid) {
        s->valid=1;s->max=score;s->sum=32768;
        for(unsigned j=0;j<8;++j)s->value[j]=(int32_t)v[j]*32768;
        return;
    }
    int32_t m=s->max>score?s->max:score;
    int32_t a=p2_exp_neg_q15(s->max-m),b=p2_exp_neg_q15(score-m);
    s->sum=p2_rne_shift15((int64_t)s->sum*a)+b;
    for(unsigned j=0;j<8;++j)s->value[j]=p2_rne_shift15((int64_t)s->value[j]*a)+(int32_t)v[j]*b;
    s->max=m;
}
static void p2_merge(state *a,const state *b) {
    if(!b->valid)return;
    if(!a->valid){*a=*b;return;}
    int32_t m=a->max>b->max?a->max:b->max;
    int32_t x=p2_exp_neg_q15(a->max-m),y=p2_exp_neg_q15(b->max-m);
    a->sum=p2_rne_shift15((int64_t)a->sum*x)+p2_rne_shift15((int64_t)b->sum*y);
    for(unsigned j=0;j<8;++j)a->value[j]=p2_rne_shift15((int64_t)a->value[j]*x)+p2_rne_shift15((int64_t)b->value[j]*y);
    a->max=m;
}
#endif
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
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
        if (op == 2) {
            p3_fast_scale_t score_scale=p3_decode_scale(real(p,21));
            for(unsigned row=0;row<rows;++row) {
                unsigned visible=word(p,11)?n-rows+row+1:n;
                unsigned ids[8];int32_t scores[8];
                for(unsigned i=0;i<visible;++i){ids[i]=i;scores[i]=dot(iq+row*8,ik+i*8,8);}
                unsigned count=visible;
                state total={0};
                unsigned chunk=(count+splits-1)/splits;
                for(unsigned start=0;start<count;start+=chunk) {
                    state partial={0};
                    for(unsigned i=start;i<start+chunk && i<count;++i) {
                        unsigned token=ids[i];
                        int16_t score=p3_scale_to_q5_11(dot(x+row*12,keys+token*12,12),score_scale);
                        p2_update(&partial,score,v+token*8);
                    }
                    p2_merge(&total,&partial);
                }
                for(unsigned j=0;j<8;++j) {
                    int64_t q=rne(total.value[j]*65536,total.sum);
                    float scaled=((float)(int32_t)q/65536.0f)*real(p,22);
                    r->output[r->count++]=course_bf16_rne_bits(scaled);
                }
            }
        } else
#endif
        {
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
                    course_int32_scale_to_q5_11(dot(x+row*12,keys+token*12,12),real(p,21),&score);
                    update(&partial,score,v+token*8);
                }
                merge(&total,&partial);
            }
            for(unsigned j=0;j<8;++j) {
                int64_t q=rne(total.value[j]*65536,total.sum);
                // Weighted average of INT8 values is in [-128,127]; its Q16
                // quotient fits INT32. Avoid an unavailable RV32 int64->float
                // helper without changing either rounding boundary.
                float scaled=((float)(int32_t)q/65536.0f)*real(p,22);
                r->output[r->count++]=course_bf16_rne_bits(scaled);
            }
        }
        }
    } else {
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
        float down_scale=real(p,20);
        for(unsigned row=0;row<rows;++row) {
            unsigned expert=word(p,14+row);
            const int8_t *gate_base=gate+expert*256;
            const int8_t *up_base=up+expert*256;
            const int8_t *down_base=down+expert*256;
            int8_t intermediate[16];
            for(unsigned j=0;j<16;++j) {
                int16_t g=p3_scale_to_q5_11(dot(x+row*16,gate_base+j*16,16),p3_decode_scale(real(p,16)*real(p,17)));
                int16_t u=p3_scale_to_q5_11(dot(x+row*16,up_base+j*16,16),p3_decode_scale(real(p,16)*real(p,18)));
                int16_t silu=p3_silu_q11(g);
                intermediate[j]=p3_q22_requantize_int8((int64_t)silu*u,p3_decode_scale(real(p,19)));
            }
            float route=real(p,23+row),scale=(real(p,19)*down_scale)*route;
            for(unsigned j=0;j<16;++j) {
                int32_t acc=dot(intermediate,down_base+j*16,16);
                r->output[r->count++]=route==0.0f?0:course_bf16_rne_bits((float)acc*scale);
            }
        }
#else
        for(unsigned row=0;row<rows;++row) {
            unsigned expert=word(p,14+row);int8_t intermediate[16];
            for(unsigned j=0;j<16;++j) {
                int16_t g,u;
                course_int32_scale_to_q5_11(dot(x+row*16,gate+expert*256+j*16,16),real(p,16)*real(p,17),&g);
                course_int32_scale_to_q5_11(dot(x+row*16,up+expert*256+j*16,16),real(p,16)*real(p,18),&u);
                course_q22_requantize_int8((int64_t)course_silu_q11(g)*u,real(p,19),&intermediate[j]);
            }
            float route=real(p,23+row),scale=(real(p,19)*real(p,20))*route;
            for(unsigned j=0;j<16;++j) {
                int32_t acc=dot(intermediate,down+expert*256+j*16,16);
                r->output[r->count++]=route==0.0f?0:course_bf16_rne_bits((float)acc*scale);
            }
        }
#endif
    }
    if(word(p,25)==1)r->primitive=(int32_t)rne((int32_t)word(p,26),word(p,27));
    if(word(p,25)==2){int32_t z=(int32_t)word(p,28);r->primitive=z<-128?-128:z>127?127:z;}
}
