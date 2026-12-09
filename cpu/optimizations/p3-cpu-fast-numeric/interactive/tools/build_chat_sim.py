import argparse
import os
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]
ROOT = Path(os.environ.get('COURSE_ROOT', PROJECT / 'sources')).resolve()
sys.path.insert(0, str(ROOT))
from scripts.run_student_mini_native_cpu import build_child

def main():
    parser = argparse.ArgumentParser(description='Build the interactive RTL SoC with a native Nano image.')
    parser.add_argument('--image-dir', type=Path, required=True)
    parser.add_argument('--work', type=Path, default=Path('/tmp/p3-chat-sim'))
    args = parser.parse_args()
    image = args.image_dir.resolve()
    work = args.work.resolve()
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    blob = (image / 'image.bin').read_bytes()
    (work / 'loader.bin').write_bytes(blob + bytes((-len(blob)) % 1936))
    os.environ['COURSE_ROOT'] = str(ROOT)
    os.environ['COURSE_NATIVE_IMAGE_DIR'] = str(image)
    os.environ['COURSE_VERILATOR_BIN'] = '/usr/bin/verilator'
    os.environ['MAKEFLAGS'] = '-j2'
    os.environ['PYTHON'] = sys.executable
    build_child(work, image)
    print(work / 'soc/gateware/obj_dir/Vsim')

if __name__ == '__main__':
    main()
