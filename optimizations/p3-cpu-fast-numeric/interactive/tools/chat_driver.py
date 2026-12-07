import argparse
import select
import subprocess
import sys
import time
from pathlib import Path

def read_until(process, marker, timeout):
    start = time.time()
    lines = []
    while time.time() - start < timeout:
        ready, _, _ = select.select([process.stdout], [], [], 0.5)
        if not ready:
            if process.poll() is not None:
                break
            continue
        line = process.stdout.readline()
        if not line:
            break
        text = line.decode('utf-8', 'replace')
        lines.append(text)
        sys.stdout.write(text)
        sys.stdout.flush()
        if marker in text:
            return True, lines
    return False, lines

def main():
    parser = argparse.ArgumentParser(description='Drive the interactive VexRiscv chat BIOS.')
    parser.add_argument('--sim', type=Path, required=True, help='Vsim executable')
    parser.add_argument('--question', required=True)
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args()
    process = subprocess.Popen([str(args.sim)], cwd=str(args.sim.parent.parent),
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ready, _ = read_until(process, 'STUDENT_CHAT_READY', 180)
    if not ready:
        process.kill()
        raise SystemExit('chat BIOS did not become ready')
    process.stdin.write((args.question + '\n').encode('utf-8'))
    process.stdin.flush()
    ok, lines = read_until(process, 'STUDENT_CHAT_DONE', args.timeout)
    process.stdin.write(b'quit\n')
    process.stdin.flush()
    time.sleep(1)
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    tokens = []
    for line in lines:
        if 'STUDENT_CHAT_TOKEN ' in line:
            tokens.append(int(line.split('token=', 1)[1].strip()))
    print('TOKENS', tokens)
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
