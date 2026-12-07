"""Wait until the GPU is free, then run the feature build.

    python code/features/wait_for_gpu_and_run.py [--pid 26264] [--min-free 6000] [--max-hours 14]

"Free" means: the named process (if any) has exited, and nvidia-smi reports at
least --min-free MiB unused on two consecutive polls one minute apart. Then
`code/features/run_all.py` runs in the foreground of this process. Everything
is logged to features/build.log.
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "features", "build.log")


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  [wait] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def gpu_free_mib():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total",
                          "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    used, total = [int(x) for x in out.strip().split(",")]
    return total - used, used, total


def pid_alive(pid):
    if not pid:
        return False
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
    return str(pid) in out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pid", type=int, default=None, help="process that must exit first")
    ap.add_argument("--min-free", type=int, default=6000)
    ap.add_argument("--poll", type=int, default=60)
    ap.add_argument("--max-hours", type=float, default=14)
    ap.add_argument("--run-args", default="")
    a = ap.parse_args()

    t0 = time.time()
    ok_polls = 0
    log(f"waiting for GPU: pid {a.pid} to exit, >= {a.min_free} MiB free twice; max {a.max_hours} h")
    while True:
        free, used, total = gpu_free_mib()
        alive = pid_alive(a.pid)
        if not alive and free >= a.min_free:
            ok_polls += 1
        else:
            ok_polls = 0
        if ok_polls >= 2:
            log(f"GPU free ({free} of {total} MiB); starting the build")
            break
        if (time.time() - t0) / 3600 > a.max_hours:
            log("gave up: max wait exceeded")
            sys.exit(2)
        if int((time.time() - t0) / a.poll) % 15 == 0:
            log(f"still waiting: pid alive={alive}, used {used}/{total} MiB")
        time.sleep(a.poll)

    args = [sys.executable, os.path.join(HERE, "run_all.py")] + (a.run_args.split() if a.run_args else [])
    rc = subprocess.call(args, cwd=ROOT, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    log(f"build finished with exit code {rc}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
