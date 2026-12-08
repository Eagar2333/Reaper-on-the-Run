"""
Reaper on the Run - Launcher
Starts all 3 services: Backend API, Reaper frontend, NCD GUIDE frontend.
"""
import subprocess
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))

def find_python():
    """Use venv Python if available, otherwise fall back to system Python."""
    venv_python = os.path.join(ROOT, "venv", "Scripts", "python.exe")
    if os.path.isfile(venv_python):
        return venv_python
    print("[WARN] No venv found at ./venv/. Using system Python.")
    print("       Run: python -m venv venv && venv\\Scripts\\pip install -r Server\\1_Server\\requirements.txt")
    print()
    return sys.executable

PYTHON = find_python()

processes = []

def kill_port(port):
    """Kill whatever process is using the given port."""
    try:
        result = subprocess.run(
            f'netstat -ano | findstr :{port} | findstr LISTENING',
            capture_output=True, text=True, shell=True
        )
        for line in result.stdout.strip().splitlines():
            pid = line.strip().split()[-1]
            subprocess.run(f'taskkill /F /PID {pid}', shell=True,
                           capture_output=True)
    except Exception:
        pass

def cleanup():
    """Kill all child processes by PID tree."""
    for p in processes:
        try:
            subprocess.run(f'taskkill /F /T /PID {p.pid}',
                           shell=True, capture_output=True)
        except Exception:
            pass

def main():
    print("=" * 50)
    print("  Reaper on the Run - Launcher")
    print("=" * 50)
    print()

    # Ask for API key
    print("This project uses Alibaba DashScope API.")
    print("Get a key at: https://bailian.console.aliyun.com/")
    print()
    api_key = input("Enter your DASHSCOPE_API_KEY: ").strip()
    if not api_key:
        print("[ERROR] API Key cannot be empty.")
        input("Press Enter to exit...")
        sys.exit(1)
    print("[OK] API Key set")
    print()

    # Select language
    print("Select language for Reaper on the Run:")
    print("  1. English (translated, may contain untranslated Chinese)")
    print("  2. Chinese (original version)")
    print()
    lang_choice = input("Enter choice (1/2): ").strip()
    if lang_choice == "2":
        game_lang = "zh"
        print("[OK] Language: Chinese")
    else:
        game_lang = "en"
        print("[OK] Language: English")
    print()

    # Build frontend
    print("=" * 50)
    print("  Building Reaper frontend...")
    print("=" * 50)
    print()

    reaper_dir = os.path.join(ROOT, "Web_Vue", "reaper_01")
    build_env = os.environ.copy()
    build_env["VITE_LANG"] = game_lang

    result = subprocess.run(
        ["npx", "vite", "build"],
        cwd=reaper_dir,
        env=build_env,
        shell=True
    )
    if result.returncode != 0:
        print("[ERROR] Frontend build failed.")
        input("Press Enter to exit...")
        sys.exit(1)
    print("[OK] Frontend built")
    print()

    # Kill any leftover processes on our ports
    print("Clearing ports...")
    kill_port(8000)
    kill_port(3000)
    kill_port(3001)
    time.sleep(1)

    # Prepare backend environment
    backend_dir = os.path.join(ROOT, "Server", "1_Server")
    backend_env = os.environ.copy()
    backend_env["DASHSCOPE_API_KEY"] = api_key
    backend_env["GAME_LANG"] = game_lang

    # Start backend
    print("[1/3] Starting backend API server (port 8000)...")
    backend = subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "main:app",
         "--host", "127.0.0.1", "--port", "8000"],
        cwd=backend_dir,
        env=backend_env
    )
    processes.append(backend)
    time.sleep(3)

    # Start Reaper frontend
    print("[2/3] Starting Reaper on the Run (port 3000)...")
    reaper = subprocess.Popen(
        ["node", "server.js"],
        cwd=reaper_dir
    )
    processes.append(reaper)

    # Start NCD GUIDE frontend
    ncd_dir = os.path.join(ROOT, "NCD_GUIDE", "ncd_guide_01")
    print("[3/3] Starting NCD GUIDE (port 3001)...")
    ncd = subprocess.Popen(
        ["node", "server.js"],
        cwd=ncd_dir
    )
    processes.append(ncd)

    print()
    print("=" * 50)
    print("  All services running!")
    print("  - Backend API:        http://localhost:8000")
    print("  - Reaper on the Run:  http://localhost:3000")
    print("  - NCD GUIDE:          http://localhost:3001")
    print("=" * 50)
    print()
    input("Press Enter to stop all services and exit...")
    cleanup()
    print("All services stopped.")

if __name__ == "__main__":
    main()
