#!/usr/bin/env python3
"""Bounded retries for explicitly invoked, repeatable build infrastructure only."""
import argparse
import subprocess
import time


def retry(argv, attempts=3, delay=3, timeout=900, runner=subprocess.run, sleep=time.sleep):
    for i in range(attempts):
        try:
            result = runner(argv, check=False, timeout=timeout)
            code = result.returncode
        except (OSError, subprocess.TimeoutExpired):
            code = 124
        if code == 0:
            return 0
        if i + 1 < attempts:
            sleep(delay * (2 ** i))
    return code if 0 < code <= 125 else 2

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--attempts', type=int, choices=range(1, 5), default=3)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('command', nargs=argparse.REMAINDER)
    a = p.parse_args()
    argv = a.command[1:] if a.command[:1] == ['--'] else a.command
    if not argv or not 1 <= a.timeout <= 1800: p.error('a command and valid timeout are required')
    raise SystemExit(retry(argv, a.attempts, timeout=a.timeout))
