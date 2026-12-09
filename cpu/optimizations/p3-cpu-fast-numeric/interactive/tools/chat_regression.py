import argparse
import json
import select
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]

def read_until(process, marker, timeout, log):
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
        log.write(text)
        log.flush()
        sys.stdout.write(text)
        sys.stdout.flush()
        if marker in text:
            return True, lines
    return False, lines

def main():
    parser = argparse.ArgumentParser(description='Replay the 12 frozen CPU questions through interactive chat.')
    parser.add_argument('--sim', type=Path, required=True)
    parser.add_argument('--sessions', type=Path, default=PROJECT / 'data/nano/sessions.json')
    parser.add_argument('--log', type=Path, default=Path('/tmp/p3-chat-regression.log'))
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args()
    rows = json.loads(args.sessions.read_text(encoding='utf-8'))['cpu']['sessions']
    process = subprocess.Popen([str(args.sim)], cwd=str(args.sim.parent.parent),
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = args.log.open('w', encoding='utf-8', buffering=1)
    ready, _ = read_until(process, 'STUDENT_CHAT_READY', 180, log)
    if not ready:
        process.kill()
        raise SystemExit('chat BIOS did not become ready')
    results = []
    for row in rows:
        process.stdin.write((row['question'] + '\n').encode('utf-8'))
        process.stdin.flush()
        ok, lines = read_until(process, 'STUDENT_CHAT_DONE', args.timeout, log)
        tokens = []
        for line in lines:
            if 'STUDENT_CHAT_TOKEN ' in line:
                tokens.append(int(line.split('token=', 1)[1].strip()))
        match = tokens == row['tokens']
        results.append(match)
        print(json.dumps({'question': row['question'], 'tokens': tokens, 'match': match},
                         ensure_ascii=True), flush=True)
    process.stdin.write(b'quit\n')
    process.stdin.flush()
    time.sleep(1)
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    log.close()
    print('RESULT', 'PASS' if all(results) else 'FAIL', len(results))
    return 0 if all(results) else 1

if __name__ == '__main__':
    raise SystemExit(main())
