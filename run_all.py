
import os
import sys
import time
import subprocess

SCRIPTS = ["bot.py", "agent.py"]


def start_process(script_name):
    print(f"Starting {script_name}...", flush=True)
    return subprocess.Popen([sys.executable, script_name])


def main():
    procs = {}
    for s in SCRIPTS:
        if os.path.exists(s):
            procs[s] = start_process(s)
        else:
            print(f"Warning: {s} not found!", flush=True)

    try:
        while True:
            for s, p in list(procs.items()):
                ret = p.poll()
                if ret is not None:
                    print(f"{s} exited with code {ret}. Restarting in 3s...", flush=True)
                    time.sleep(3)
                    procs[s] = start_process(s)
            time.sleep(2)
    except KeyboardInterrupt:
        print("Stopping all bots...", flush=True)
        for p in procs.values():
            p.terminate()


if __name__ == "__main__":
    main()
