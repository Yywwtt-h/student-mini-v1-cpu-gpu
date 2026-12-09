# Interactive CPU chat

This directory upgrades the optimized CPU P3 build from a one-shot frozen-prompt
image to a runtime chat loop on the same VexRiscv RTL target.

## What changed

- `sources/integration/litex/native_nano_bios/student_mini_native_session.c`
  now runs a UART chat loop instead of a single image prompt.
- The prompt is built at runtime:
  `[BOS, USER, ...tokenized question..., ASSISTANT]`
- The frozen tokenizer segments in the model image are used to map UTF-8
  characters to token IDs; unknown codepoints map to `UNK=5`.
- Generation is still `mini_native_generate`, with the same 12-token limit,
  EOS handling and P1/P2/P3 callbacks.
- The image `prompt.tokens.u32` segment is no longer the runtime input; it is
  ignored.  The image still carries weights, scales, tokenizer, scratch and
  output buffers.

## Console protocol

Boot prints:

```text
STUDENT_CHAT_READY
student-mini>
```

For each question:

```text
STUDENT_CHAT_BEGIN prompt_tokens=8
STUDENT_CHAT_STATUS status=0 count=11 cycles=0:9663201 ...
STUDENT_CHAT_TOKEN step=0 token=67
...
STUDENT_CHAT_TEXT 我无法获知实时天气。
STUDENT_CHAT_DONE count=11 p1=1 p2=10 p3=36
```

`quit` or `exit` leaves the chat loop.

## Verified interaction

`根号5=？`

- prompt tokens: `[1, 2, 5, 5, 5, 5, 111, 3]`
- generated tokens: `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`
- text: **我无法获知实时天气。**
- cycles: `9,663,201`
- 100 MHz equivalent: **96.63 ms**

The 12 frozen CPU questions were replayed through the interactive loop;
**12/12 token sequences match** the released CPU sessions.

Evidence:

- [`results/chat-sqrt5.txt`](results/chat-sqrt5.txt)
- [`results/chat-regression-12of12.txt`](results/chat-regression-12of12.txt)

## Build and run

```bash
# Build Vsim from the native Nano image
python tools/build_chat_sim.py --image-dir /path/to/sqrt5-image --work /tmp/p3-chat-sim

# Ask one question
python tools/chat_driver.py \
  --sim /tmp/p3-chat-sim/soc/gateware/obj_dir/Vsim \
  --question '根号5=？'

# Replay all 12 frozen questions
python tools/chat_regression.py \
  --sim /tmp/p3-chat-sim/soc/gateware/obj_dir/Vsim
```

The scripts expect the WSL/LiteX/RISC-V/Verilator environment used by
`sources/scripts/run_student_mini_native_cpu.py`.

## Boundary

This is RTL functional/interactive evidence, not physical/post-layout
evidence yet.  The CPU physical implementation and gate-level Q&A are tracked
separately under `../physical-cpu/`.
