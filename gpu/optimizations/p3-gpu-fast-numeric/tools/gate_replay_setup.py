import sys, json, re
from pathlib import Path
ROOT=Path('/home/ywt/gpu-resignoff/sources')
sys.path.insert(0,str(ROOT))
try:
    from scripts.run_student_mini_gpu_gate_power import replay_port_order
    print('imported replay_port_order')
except Exception as e:
    print('import failed', type(e).__name__, e)
    raise
base=Path('/home/ywt/gpu-resignoff/gate-replay/netlists')
changed=replay_port_order(base/'top.v', base/'partition-top.v', base/'replay-top.v')
print('reordered', len(changed), changed[:3])
staged=json.loads((ROOT/'grading/evidence/vortex-physical/staged-openram-banked-manifest.json').read_text())
models=[row['artifacts'][name]['path'] for row in staged['macros'] for name in row['artifacts'] if name.endswith('.v')]
print(models)
print(Path('/home/ywt/src/orfs-clean-aabf2a/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').exists())
