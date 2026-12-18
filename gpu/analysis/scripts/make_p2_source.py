#!/usr/bin/env python3
"""Generate the P2 device-only fast-numeric source from the P3-patched parent.

The parent file is kept as parent-student_mini_scalar.c for reproducible
patching.  This script only writes the transformed source; it does not build
or run RTL.
"""
from pathlib import Path

ROOT = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu/gpu/optimizations/p2-gpu-fast-numeric")
parent = (ROOT / "parent-student_mini_scalar.c").read_text(encoding="utf-8")

helpers = r'''static int16_t p3_silu_q11(int32_t value_q5_11) {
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
#endif'''
old_helpers = '''static int16_t p3_silu_q11(int32_t value_q5_11) {
    return course_gpu_silu_q11(value_q5_11);
}
#endif'''
if parent.count(old_helpers) != 1:
    raise SystemExit("helper anchor not unique/found")
body = parent.replace(old_helpers, helpers, 1)

old_open = '''    if(op<3) {
        for(unsigned row=0;row<rows;++row) {
            unsigned visible=word(p,11)?n-rows+row+1:n;
            unsigned ids[8];int32_t scores[8];
            for(unsigned i=0;i<visible;++i){ids[i]=i;scores[i]=dot(iq+row*8,ik+i*8,8);}
            unsigned count=visible;
            if(op==1) {'''
new_open = r'''    if(op<3) {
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
            if(op==1) {'''
if body.count(old_open) != 1:
    raise SystemExit("open anchor not unique/found")
body = body.replace(old_open, new_open, 1)

old_close = '''                r->output[r->count++]=course_bf16_rne_bits(scaled);
            }
        }
    } else {
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
        float down_scale=real(p,20);'''
new_close = '''                r->output[r->count++]=course_bf16_rne_bits(scaled);
            }
        }
        }
    } else {
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
        float down_scale=real(p,20);'''
if body.count(old_close) != 1:
    raise SystemExit("close anchor not unique/found")
body = body.replace(old_close, new_close, 1)

(ROOT / "student_mini_scalar_p2.c").write_text(body, encoding="utf-8")
print("wrote", ROOT / "student_mini_scalar_p2.c")
