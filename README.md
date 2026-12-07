# Bidirectional Filipino-Baybayin Transliteration

## How to Run

Please install [uv](https://docs.astral.sh/uv/getting-started/installation/), using,

```
pip install uv
```

### Run

Clone the repo, and run the following,

```
uv run altproject
```

### Build

To build the project as an executable, you must install Rust by either downloading from [here](https://rust-lang.org/tools/install/), or if you're in Windows,

```
winget install Rustlang.Rustup
```

Then, build the .exe for the server,

```
uv run --no-project scripts/build_exe.py
```

Then, install the application,

```
cd altproject-frontend
pnpm run tauri build
```
