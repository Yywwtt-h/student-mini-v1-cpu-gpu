#!/usr/bin/env python3
"""C1 format/config variant study on the frozen P3 vectors (host scalar model).

Variant `sat8`: same Q5.11 code and representation, but saturation range is
tightened from [-16,16) to [-8,8) (clamp at 16384/16383 in Q5.11 units).
We first predict which frozen P3 records must change from the input dot
products and scales, then compile and run the host scalar model with the
variant operator and compare against the standard host output and golden.
This is an analysis-only experiment; no release or device code is changed.
"""
from __future__ import annotations

import ctypes
import json
import shutil
import struct
import subprocess
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
SRC = REPO / "gpu/sources/software"
VECTORS = Path("/home/ywt/gpu-resignoff/sources/data/golden/vectors.jsonl")
INPUT_IMAGE = Path("/home/ywt/gpu-resignoff/sources/build/student-mini/input-images/d56e95aa4f195328b50f3a65f854c00f2c4e489b5c23041b03148bcd44ed70ec/inputs.bin")
RECORD_BYTES = 1936
WORK = Path("/tmp/gpu_format_variants")
OUT = REPO / "gpu/evidence/handcalc/format-variants.json"


class Result(ctypes.Structure):
    _fields_ = [
        ("status", ctypes.c_uint32),
        ("count", ctypes.c_uint32),
        ("selected_count", ctypes.c_uint32),
        ("output", ctypes.c_uint16 * 32),
        ("selected", ctypes.c_uint8 * 8),
        ("primitive", ctypes.c_int32),
    ]


def build_lib(name: str, op_source: str) -> Path:
    d = WORK / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    shutil.copytree(SRC / "include", d / "include")
    (d / "student_mini_scalar.c").write_text((SRC / "student_mini_scalar.c").read_text(encoding="utf-8"), encoding="utf-8")
    (d / "operator_scalar.c").write_text(op_source, encoding="utf-8")
    out = d / f"lib{name}.so"
    subprocess.run(
        ["gcc", "-O2", "-shared", "-fPIC", "-I", str(d),
         str(d / "student_mini_scalar.c"), str(d / "operator_scalar.c"), "-o", str(out)],
        check=True,
    )
    return out


def load_lib(path: Path):
    lib = ctypes.CDLL(str(path))
    lib.student_mini_execute.argtypes = [ctypes.c_char_p, ctypes.POINTER(Result)]
    lib.student_mini_execute.restype = None
    return lib


def round_even_div(num: int, den: int) -> int:
    assert num >= 0 and den > 0
    q, r = divmod(num, den)
    if 2 * r > den or (2 * r == den and (q & 1)):
        q += 1
    return q


def q5_11(value: int, scale: float) -> int:
    bits = struct.unpack("<I", struct.pack("<f", scale))[0]
    exp = (bits >> 23) & 0xFF
    sig = 0x800000 | (bits & 0x7FFFFF)
    mag = abs(value)
    prod = mag * sig
    shift = exp - 139
    scaled = prod << shift if shift >= 0 else round_even_div(prod, 1 << -shift)
    if value < 0:
        return -32768 if scaled >= 32768 else -scaled
    return 32767 if scaled >= 32767 else scaled


def predict_sat8_changes(vectors: list[dict]) -> tuple[set[int], dict]:
    changed = set()
    total_conversions = 0
    would_sat8 = 0
    sat8_but_not16 = 0
    per_record = []
    for ordinal, item in enumerate(vectors):
        if item["case"]["operator"] != "p3" or item["golden"]["expected_status"] != "OK":
            continue
        inp = item["inputs"]
        rows = item["case"]["shape"].get("rows", 0)
        s = inp["scales"]
        input_s = float(s["input"])
        gate_s = float(s["gate"])
        up_s = float(s["up"])
        rc = 0
        for row in range(rows):
            x = inp["activations"][row]
            expert = inp["expert_ids"][row]
            for j in range(16):
                for which, mat, sc in (("g", inp["gate"], input_s * gate_s),
                                       ("u", inp["up"], input_s * up_s)):
                    vec = mat[expert][j]
                    val = sum(int(x[t]) * int(vec[t]) for t in range(16))
                    q = q5_11(val, sc)
                    total_conversions += 1
                    if abs(q) >= 16384:
                        would_sat8 += 1
                        if abs(q) < 32768:
                            sat8_but_not16 += 1
                            rc += 1
        if rc:
            changed.add(ordinal)
        per_record.append(dict(ordinal=ordinal, case_id=item["case"]["id"],
                               expected_changed=bool(rc), saturating_conversions=rc))
    return changed, dict(total_conversions=total_conversions,
                         conversions_saturating_at_8=would_sat8,
                         conversions_in_8_to_16=sat8_but_not16)


def run_lib(lib, image: bytes, ordinals: list[int]):
    outputs = {}
    for ordinal in ordinals:
        rec = image[ordinal * RECORD_BYTES:(ordinal + 1) * RECORD_BYTES]
        res = Result()
        lib.student_mini_execute(rec, ctypes.byref(res))
        outputs[ordinal] = dict(status=res.status, count=res.count,
                                bits=list(res.output[:res.count]))
    return outputs


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    vectors = [json.loads(l) for l in VECTORS.read_text(encoding="utf-8").splitlines() if l.strip()]
    image = INPUT_IMAGE.read_bytes()
    assert len(image) == len(vectors) * RECORD_BYTES
    p3_ords = [i for i, v in enumerate(vectors) if v["case"]["operator"] == "p3"]

    standard_op = (SRC / "operator_scalar.c").read_text(encoding="utf-8")
    old_sat = """    if (value < 0) {
        *result = scaled >= 32768u ? INT16_MIN : (int16_t)-(int32_t)scaled;
    } else {
        *result = scaled >= 32767u ? INT16_MAX : (int16_t)scaled;
    }"""
    new_sat = """    if (value < 0) {
        *result = scaled >= 16384u ? (int16_t)-16384 : (int16_t)-(int32_t)scaled;
    } else {
        *result = scaled >= 16383u ? (int16_t)16383 : (int16_t)scaled;
    }"""
    # Note: course_int32_scale_to_q5_11 uses one-line branch form in the frozen source.
    old_oneline = """    if (value < 0) {
        *result = scaled >= 32768u ? INT16_MIN : (int16_t)-(int32_t)scaled;
    } else {
        *result = scaled >= 32767u ? INT16_MAX : (int16_t)scaled;
    }"""
    if old_oneline not in standard_op:
        # locate and replace the two saturation lines robustly
        import re
        pattern = re.compile(r"if \(value < 0\) \{\s*\*result = scaled >= 32768u \? INT16_MIN : \(int16_t\)-\(int32_t\)scaled;\s*\} else \{\s*\*result = scaled >= 32767u \? INT16_MAX : \(int16_t\)scaled;\s*\}")
        if not pattern.search(standard_op):
            raise SystemExit("saturation anchor not found")
        variant_op = pattern.sub(new_sat, standard_op, count=1)
    else:
        variant_op = standard_op.replace(old_oneline, new_sat, 1)
    round_anchor = """    if (remainder > half || (remainder == half && (denominator & 1u) == 0u &&
                             (quotient & 1u))) {
        ++quotient;
    }"""
    if round_anchor not in standard_op:
        raise SystemExit("rounding anchor not found")
    trunc_op = standard_op.replace(round_anchor, "    /* variant: round toward zero (no RNE increment) */", 1)
    lib_std = load_lib(build_lib("std", standard_op))
    lib_var = load_lib(build_lib("sat8", variant_op))
    lib_trunc = load_lib(build_lib("round_trunc", trunc_op))
    std = run_lib(lib_std, image, p3_ords)
    var = run_lib(lib_var, image, p3_ords)
    trunc = run_lib(lib_trunc, image, p3_ords)

    predicted_changed, pred_stats = predict_sat8_changes(vectors)
    golden_ok = 0
    std_ok = 0
    changed_records = []
    changed_bits = 0
    total_bits = 0
    status_changed = 0
    for ordinal in p3_ords:
        vec = vectors[ordinal]
        gold = vec["golden"]
        if gold["expected_status"] != "OK":
            continue
        total_bits += len(gold["output_bits"])
        std_bits = std[ordinal]["bits"]
        var_bits = var[ordinal]["bits"]
        if std_bits == gold["output_bits"]:
            std_ok += 1
        if var_bits == gold["output_bits"]:
            golden_ok += 1
        if std_bits != var_bits:
            changed_records.append(ordinal)
            nd = sum(1 for a, b in zip(std_bits, var_bits) if a != b)
            changed_bits += nd
        if std[ordinal]["status"] != var[ordinal]["status"]:
            status_changed += 1
    measured_changed = set(changed_records)
    true_pos = len(predicted_changed & measured_changed)
    false_pos = len(predicted_changed - measured_changed)
    false_neg = len(measured_changed - predicted_changed)
    trunc_changed_records = []
    trunc_changed_bits = 0
    for ordinal in p3_ords:
        if vectors[ordinal]["golden"]["expected_status"] != "OK":
            continue
        if std[ordinal]["bits"] != trunc[ordinal]["bits"]:
            trunc_changed_records.append(ordinal)
            trunc_changed_bits += sum(1 for a, b in zip(std[ordinal]["bits"], trunc[ordinal]["bits"]) if a != b)
    payload = dict(
        schema_version=1,
        variant="sat8: Q5.11 saturation range tightened from [-16,16) to [-8,8)",
        input_image=str(INPUT_IMAGE),
        input_image_sha=__import__("hashlib").sha256(image).hexdigest(),
        p3_records=len(p3_ords),
        p3_ok_records=sum(1 for o in p3_ords if vectors[o]["golden"]["expected_status"] == "OK"),
        standard_host_matches_golden=std_ok,
        variant_host_matches_golden=golden_ok,
        predicted=pred_stats,
        measured_changed_records=len(measured_changed),
        measured_changed_bits=changed_bits,
        measured_total_bits=total_bits,
        measured_status_changed_records=status_changed,
        prediction_confusion=dict(true_positive=true_pos, false_positive=false_pos, false_negative=false_neg),
        prediction_records=sorted(predicted_changed),
        measured_records=sorted(measured_changed),
        round_trunc=dict(
            variant="round_trunc: replace RNE division tie/remainder increment by truncation toward zero in Q5.11/Q22 conversions",
            changed_records=len(trunc_changed_records),
            changed_bits=trunc_changed_bits,
            first_changed_records=trunc_changed_records[:20],
        ),
    )
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
