import subprocess

FRONTEND_DIR = "altproject-frontend"

def run_command(command: str, capture_output=True):
    result = subprocess.run(command.split(" "), capture_output=capture_output, text=True, check=False)
    return result

def get_triple():
    command = "rustc --print host-tuple"
    result = run_command(command)
    return result.stdout.strip()

def main():
    try:
        triple = get_triple()
    except FileNotFoundError:
        print("Rust/Cargo is not installed!")
        return

    DATA_SRC_DST = "data;data"

    command = f"""uv run pyinstaller src/altproject/api.py --noconsole --onefile --clean --paths src --name api-server-{triple} --distpath {FRONTEND_DIR}/src-tauri/binaries --add-data {DATA_SRC_DST} --hidden-import=uvicorn.logging --hidden-import=uvicorn.loops.auto --hidden-import=uvicorn.protocols.http.auto --hidden-import=uvicorn.protocols.websockets.auto --hidden-import=uvicorn.lifespan.on"""
    run_command(command, False)

if __name__ == "__main__":
    main()
