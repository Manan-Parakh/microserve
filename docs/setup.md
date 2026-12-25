# MicroServe: Machine Setup

How to rebuild my development environment from scratch, and why each step exists.
Following this top to bottom on a fresh machine should give the same result.

## Machine

| | |
|---|---|
| Laptop | Lenovo Legion Pro 5 |
| GPU | NVIDIA RTX 5070 Laptop, 8 GB, Blackwell, compute capability 12.0 |
| RAM | 16 GB |
| OS | Windows 11 + WSL2, Ubuntu 26.04.1 LTS |
| GPU driver | Windows only (621.47). Never install a Linux NVIDIA driver inside WSL. |

## Status

- [x] 0. System tools (poppler-utils)
- [x] 1. WSL2 + Ubuntu, `.wslconfig`
- [x] 2. Shell: `.bashrc`, `.profile`, aliases
- [x] 3. Git + SSH + first push
- [x] 4. Cursor connected to WSL
- [x] 5. uv project + Python 3.12 + PyTorch
- [x] 6. `scripts/hello_gpu.py` (written, first run done: 32.7 TFLOPS; prediction not recorded)
- [x] 7. Doc automation: `/tidy-docs` skill + pre-commit hook
- [ ] 8. This document complete

---

## 0. System tools

Claude was unable to read PDFs in Linux: its PDF reader needs `pdftoppm`, which comes from `poppler-utils`.

```bash
sudo apt update && sudo apt install -y poppler-utils
```

`apt` installs system programs and is fine to use. The guardrail is no `sudo pip`: nothing goes into the system Python.

---

## 1. WSL2 + `.wslconfig`

**Why:** `.wslconfig` was not there. WSL could have taken the entire memory, causing Windows to crash or slow down.

The file lives on the **Windows** side (`C:\Users\manan\.wslconfig`), because Windows reads it when it starts the WSL VM.

```bash
nano /mnt/c/Users/manan/.wslconfig
```

```ini
[wsl2]
memory=10GB
swap=8GB
```

Apply it from **PowerShell** (this stops everything running in WSL):

```powershell
wsl --shutdown
```

**Verify:**

```bash
free -h
# Mem total ≈ 9.7Gi (10 GiB minus what the kernel keeps for itself), Swap total = 8.0Gi
```

---

## 2. Shell: `.bashrc`, `.profile`, aliases

### How the startup files run

- `~/.bashrc` runs for every **interactive** shell (new tabs, Cursor terminals, shells started inside other shells).
- `~/.profile` runs for **login** shells (opening Ubuntu). It runs `.bashrc` first, *then* runs its own code.
- `.bashrc` lines 6–9 stop early for non-interactive shells.

### Fix 1: Duplicate PATH entries from `.bashrc`

**Problem:** `.bashrc` added `~/.local/bin` to PATH without checking whether it was already there, so every nested shell added another copy.

In `~/.bashrc`, replaced:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

with:

```bash
# Add ~/.local/bin (uv, user tools) to PATH, unless it's already there
case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;                        # already present: do nothing
    *) export PATH="$HOME/.local/bin:$PATH" ;;        # missing: add it to the front
esac
```

### Fix 2: Duplicate PATH entries from `.profile`

**Problem:** `.profile` runs `.bashrc`, and then more code that adds `~/.local/bin` again without checking.

In `~/.profile`, replaced:

```bash
# set PATH so it includes user's private bin if it exists
if [ -d "$HOME/.local/bin" ] ; then
    PATH="$HOME/.local/bin:$PATH"
fi
```

with:

```bash
# set PATH so it includes user's private bin if it exists (and isn't already there)
if [ -d "$HOME/.local/bin" ] ; then
    case ":$PATH:" in
        *":$HOME/.local/bin:"*) ;;
        *) PATH="$HOME/.local/bin:$PATH" ;;
    esac
fi
```

**Why keep both blocks instead of deleting one:** each file covers shells the other doesn't.

- Delete the `.profile` block, and non-interactive shells lose `~/.local/bin`, because `.bashrc` stops at lines 6–9 for them.
- Delete the `.bashrc` block, and Cursor terminals that are interactive but not login shells might not get it.

### Aliases

`.bashrc` loads `~/.bash_aliases` automatically (lines 104–106), so aliases go there.

```bash
nano ~/.bash_aliases
```

```bash
alias ms='cd ~/microserve'    # jump to the project
alias gs='git status'
```

### Verify

Open a **new** terminal (shells that are already running keep their old PATH):

```bash
echo "$PATH" | tr ':' '\n' | grep -c "^$HOME/.local/bin$"   # expect 1
echo "$PATH" | tr ':' '\n' | cat -n                         # every PATH folder, numbered
type gs                                                     # shows what an alias expands to
```

**Note:** `/mnt/c/Users/manan/.local/bin` also shows up in PATH. WSL appends the Windows PATH, and that folder has Windows tools (`uv.exe`, `poetry.exe`). It's harmless: Linux looks for an exact name, so `uv` never runs `uv.exe`.

---

## 3. Git + SSH + first push

### Identity (done)

```bash
git config --global user.name "Manan-Parakh"
git config --global user.email "<github email>"
git config --global --list        # verify
```

### SSH key (done)

An ed25519 key at `~/.ssh/id_ed25519` (private, permissions `-rw-------`) and `~/.ssh/id_ed25519.pub` (public, added to GitHub).

```bash
ssh -T git@github.com
# Expect: "Hi Manan-Parakh! You've successfully authenticated..."
# The exit code is 1 even on success, because GitHub gives no shell access.
```

### First push

Created an empty **public** repo `microserve` on GitHub (no README, .gitignore or license, so the first push isn't rejected).

```bash
git config --global init.defaultBranch main      # new repos start on `main`, like GitHub
git init
git add .gitignore README.md docs/               # name files explicitly instead of `git add .`
git commit -m "Initial commit: roadmap, setup notes, gitignore"
git remote add origin git@github.com:Manan-Parakh/microserve.git
git push -u origin main
```

`-u` sets `origin/main` as the default for this branch, so from then on plain `git push` / `git pull` work.

**Verify:**

```bash
git remote -v
git status        # "Your branch is up to date with 'origin/main'"
```

---

## 4. Cursor + WSL

Already in place: the Cursor server lives in `~/.cursor-server` and provides the `cursor` command inside WSL.

```bash
cd ~/microserve && cursor .
```

**Verify:** bottom-left shows **WSL: Ubuntu**; in Cursor's terminal, `pwd` is `/home/manan/microserve` and `uname -r` ends in `microsoft-standard-WSL2`.
Never open the project via `\\wsl$\...` from Windows Explorer (slow, like `/mnt/c`).

---

## 5. uv + Python 3.12 + PyTorch

uv was already installed before Phase 0 (`~/.local/bin/uv`), and so was uv's Python 3.12.

```bash
uv --version
which -a uv                          # only /home/manan/.local/bin/uv
uv python list --only-installed      # 3.12.16 from uv; /usr/bin/python3.14 is Ubuntu's system Python: never touch it
```

### Create the project

```bash
uv init --package --python 3.12
```

- `--package`: `src/microserve/` layout + a build system, so `microserve` is importable like a real package.
- `--python 3.12`: writes `.python-version` and `requires-python` in `pyproject.toml` (narrowed to `>=3.12,<3.13`).

### PyTorch from the CUDA wheel index

- Blackwell needs CUDA ≥ 12.8; the driver supports up to CUDA 13.5 → picked **torch 2.15.0 + cu132**.
- The wheel bundles its own CUDA runtime, so no CUDA toolkit is needed.

```bash
uv add torch --index pytorch-cu132=https://download.pytorch.org/whl/cu132
uv sync
```

In `pyproject.toml`, added `explicit = true` by hand so *only* torch comes from that index:

```toml
[tool.uv.sources]
torch = [{ index = "pytorch-cu132" }]

[[tool.uv.index]]
name = "pytorch-cu132"
url = "https://download.pytorch.org/whl/cu132"
explicit = true
```

**Since Phase 1 ([ADR-0004](adr/0004-torch-cpu-and-cuda-extras.md)):** torch is no longer a plain dependency.
It's two conflicting extras, `cu132` (this laptop) and `cpu` (CI), both pinned to the same version.
Sync with `uv sync --extra cu132` (or `just sync`). A bare `uv sync` installs **no** torch.

- `.venv/`: the environment (Python link + packages). Git-ignored, rebuildable.
- `uv.lock`: exact versions + checksums of everything. **Committed.**
- `uv run <cmd>`: runs inside `.venv`, no activation needed.

**Verify:**

```bash
uv run python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
# 2.15.0+cu132 13.2 True
```

---

## 6. `scripts/hello_gpu.py`

Prints the stack, checks the GPU, times a matmul.

```bash
uv run python scripts/hello_gpu.py
```

What I learned from it:

- **Versions:** `sys` gives interpreter info. Output walks the stack: Python → PyTorch → CUDA runtime bundled in the wheel → cuDNN → GPU.
- **Constants** are in CAPITALS by convention.
- `assert condition, message` stops the program with the message if the condition is false.
- **CUDA events:** `start.record()` / `end.record()` are timestamps recorded *on the GPU*. A CPU timer would only measure queueing, because the CPU queues GPU work and moves on.
- `torch.cuda.synchronize()` makes the CPU wait for the GPU: after warm-up (so setup isn't timed) and before reading the events.
- **TFLOPS:** an N×N matmul does N³ multiply-adds = `2·N³` FLOPs; divide by seconds and 1e12.
- `if __name__ == "__main__":` runs `main()` only when the file is executed directly, not when imported.

**Result** (first run):

```
Python        : 3.12.16
PyTorch       : 2.15.0+cu132
CUDA (torch)  : 13.2
cuDNN         : 92600
GPU           : NVIDIA GeForce RTX 5070 Laptop GPU
Compute cap.  : 12.0
Matmul        : 4096x4096 fp16, 4.206 ms/iter, 32.7 TFLOPS
OK
```

---

## 7. Doc automation: `/tidy-docs` skill + pre-commit hook

**Why:** so I can drop rough comments and code snippets into the Inbox at the bottom of this file
and have my docs brought up to date before each commit.

1. A Claude Code skill, `/tidy-docs` (`.claude/skills/tidy-docs/SKILL.md`), which I run before every commit. It:
   - sorts each Inbox note into the right section of this file and updates the Status checklist,
   - updates the other maintained docs (`README.md` for now) to match what's being committed,
   - proposes lines for anything I changed but didn't write a note about.

   To have it maintain another doc, add a row to the **Maintained docs** table in `SKILL.md`.
2. A pre-commit hook, `setup-inbox-empty`, that blocks the commit while the Inbox has notes. It runs
   `scripts/check-setup-inbox.sh` and is defined in `.pre-commit-config.yaml`, alongside the Ruff and file hygiene hooks.
   Turn it on once per clone with `pre-commit install`. Bypass once with `git commit --no-verify`.
   (Until Phase 1 this was `.githooks/pre-commit` + `git config core.hooksPath .githooks`. pre-commit refuses to
   install while `core.hooksPath` is set, so it was moved; see [ADR-0005](adr/0005-pre-commit-hooks.md).)

**Before each commit:** `/tidy-docs` → review `git diff` → `git add` → `git commit`.

---

## GPU check

```bash
which nvidia-smi     # /usr/lib/wsl/lib/nvidia-smi (provided to WSL by the Windows driver)
nvidia-smi
nvidia-smi --query-gpu=name,compute_cap,driver_version --format=csv
```

- **KMD Version** is the Windows kernel driver, the only real driver.
- **CUDA UMD Version** is the highest CUDA version the driver supports. It does *not* mean the CUDA toolkit is installed (no toolkit until Phase 13).

---

## Full rebuild check (Phase 0 done-when)

```bash
cd ~/microserve
rm -rf .venv && uv sync --extra cu132 && uv run python scripts/hello_gpu.py
```

---

## Inbox

Rough notes go here. They get sorted into the sections above before each commit.
