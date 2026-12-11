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
- [ ] 3. Git + SSH + first push (identity and SSH done, push pending)
- [ ] 4. Cursor connected to WSL
- [ ] 5. uv project + Python 3.12 + PyTorch (uv installed)
- [ ] 6. `scripts/hello_gpu.py`
- [ ] 7. This document complete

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

_TODO_

---

## 4. Cursor + WSL

_TODO_ (the repo lives in `~/microserve`, never on `/mnt/c` or `/mnt/d`)

---

## 5. uv + Python 3.12 + PyTorch

uv was already installed before Phase 0: 0.13.6 at `~/.local/bin/uv`.

```bash
uv --version
which -a uv      # only /home/manan/.local/bin/uv
```

_TODO:_ pin Python 3.12, `uv init --package`, PyTorch from the CUDA wheel index.

---

## 6. `scripts/hello_gpu.py`

_TODO_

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
rm -rf .venv && uv sync && uv run python scripts/hello_gpu.py
```
