---
name: shell-audit
description: Audit and speed up a user's shell configuration (zsh and bash) for both coding agents and human terminals. Benchmarks startup across agent, TTY, and time-to-first-prompt modes, profiles slow init blocks, checks agent logs and shell history for POSIX alias crashes and unused frameworks, recommends evidence-backed fixes, and applies TTY-gated improvements with before/after verification. Use when asked to audit, benchmark, clean up, or speed up zsh/bash startup or fix agent shell friction.
---

# Shell Audit & Optimization

Audit a user's shell setup (`zsh` and `bash`) to eliminate slow startup, slow first-prompt rendering, bloated agent shell snapshots, and POSIX command overrides while preserving the human terminal experience.

## Rules

- **Audit first, edit second.** Never modify dotfiles until you have measured baseline timings, checked real usage, and received approval on which recommendations to apply.
- **Protect secrets.** Shell configs often contain API keys or tokens. Never echo secret values in replies, and never stage or commit pre-existing secret lines in dotfiles repos.
- **Follow symlinks.** Resolve `readlink -f` on rc files before editing so stow/dotfiles repos stay intact.
- **Measure honesty.** Never inflate agent time savings by multiplying full interactive startup by every command if the agent caches a shell snapshot (e.g. Claude Code). Measure session startup, snapshot load time, and human time-to-first-prompt separately.
- **Inspect before caching.** Never cache `eval "$(tool init ...)"` verbatim without reading its output first — some init scripts embed dynamic `PATH` values or eager hooks that must be stripped or deferred.
- **Check real usage before recommending removal.** Query `~/.zsh_history` / `~/.bash_history` before suggesting removing a framework or plugin, and list every quiet default (especially history settings) that needs a native replacement.

---

## Phase 1: Inventory & Baseline Benchmarks

1. **Discover shell and config files**:
   - Check `$SHELL`, OS (`uname -s`), and existing rc/profile files (`~/.zshrc`, `~/.zshenv`, `~/.zprofile`, `~/.bashrc`, `~/.bash_profile`, `~/.profile`, plus local sourced files).
   - On macOS, check whether `~/.hushlogin` exists (its absence causes `/usr/bin/login` to scan `/var/log/asl` on every new terminal tab/window, often adding 200–1,000+ ms).
   - Check `readlink -f` to see if files are managed by a dotfiles repo (e.g. GNU Stow) and check `git status` in that repo.

2. **Benchmark startup (5-run median)** across all relevant modes using Python `subprocess` and `pty`:
   - `zsh -f -i -c exit` (bare zsh baseline, no global or user rcs)
   - `zsh -c exit` (non-interactive baseline — matches most agent tool calls)
   - `zsh -l -c exit` (login non-interactive — exposes `.zprofile` overhead like `brew shellenv`)
   - `zsh -i -c exit` (non-TTY / piped, `stdin=DEVNULL` — matches agent snapshot capture)
   - `zsh -i -c exit` (PTY with `TERM=dumb` — matches agent PTY runners)
   - `zsh -i -c exit` and `zsh -l -i -c exit` (PTY with `TERM=xterm-256color` — matches human terminal rc load)
   - **Time-to-first-prompt** (PTY running `zsh -l -i` until the prompt character renders, both in `$HOME` and in a typical git/project repo — captures `precmd` hooks and prompt render cost that `zsh -i -c exit` misses)
   - `zsh --no-globalrcs -i -c exit` (detects `/etc/zsh/zshrc` global `compinit` overhead on Linux)
   - `bash -c exit`, `bash -l -c exit`, `bash -i -c exit` (piped and PTY)

3. **Profile each init block in isolation** (`zsh -f -i -c '<snippet>'`, 3–5 run median):
   - Frameworks: Oh My Zsh (also check `zstyle ':omz:update' mode auto`, which causes periodic ~1s stalls), Prezto, Zim, Antigen, Zinit
   - Version managers: `pyenv init -`, `sdkman-init.sh`, `nvm.sh`, `fnm env`, `rbenv init`, `mise activate`, `conda`
   - Prompts & interactive tools: `starship` (also run `starship timings` in a project directory to catch slow runtime/cloud modules like `nodejs`, `package`, `aws`, `gcloud`, `git_status`), `powerlevel10k`, `zoxide`, `atuin`, `tirith`, `zsh-syntax-highlighting`, `zsh-autosuggestions`, terminal shell integrations (e.g. iTerm2 integration when using another terminal)
   - Completions & subshells: eager completion sourcing (e.g. `#compdef` files sourced directly), duplicate `compinit` calls (often hidden inside installer blocks or `eval "$(<cli> autocomplete ...)"`), `compctl` outside TTY gates, and subshell forks like `$(brew shellenv)`, `$(mkcert -CAROOT)`, `$(uname -s)`, or `$(cat "$file")`

---

## Phase 2: Usage, Agent Impact & Conflict Evidence

Run read-only checks to ground every recommendation in numbers:

1. **Human vs agent command volume**:
   - Count commands in the last 30 days (or last calendar month) from `~/.zsh_history` (extended format `: <ts>:0;...`) or `~/.bash_history`.
   - Count agent shell tool calls over the same window across installed agent log directories (`~/.claude*/projects/**/*.jsonl`, `~/.codex/`, etc.).

2. **Agent shell snapshots**:
   - Inspect `~/.claude*/shell-snapshots/` for snapshot count, byte size, line count, function count, and alias count.
   - Measure `zsh -c "source <latest-snapshot> && true"` (5-run median) versus plain `zsh -c exit` to isolate per-command snapshot overhead.

3. **POSIX overrides & agent friction**:
   - List active interactive aliases and functions shadowing standard tools: `ls`, `cat`, `rm`, `du`, `df`, `find`, `grep`, `egrep`, `fgrep`, `sed`, `awk`, `diff`, `cp`, `mv`, `head`, `tail`, `ps`, `man`, `history`, `cd`, `ex`, `fd`.
   - Search recent agent logs for crashes and workarounds (`command ls`, `/bin/ls`, `command cat`, `/bin/cat`, `command grep`, `batcat`, `eza`, `dust`, `trash-cli`).

4. **Leaks & duplicate work**:
   - Check stale directories/symlinks (e.g. `~/.local/state/fnm_multishells`, `/tmp/fnm*`, `/run/user/*/fnm*`, old `~/.zcompdump*` PID files).
   - Check for duplicate `source` calls or `PATH` setup repeated across `~/.zshenv`, `~/.zprofile`, and `~/.zshrc` (e.g. `.cargo/env`, `mise/shell.sh`, duplicate completion sources, dead SDK paths).
   - Check `.zshenv`-sourced scripts for slow POSIX `while` loops over `$PATH` that run on every non-interactive command.
   - On Linux/Debian/Ubuntu, check `/etc/zsh/zshrc` for `skip_global_compinit`.

5. **Framework usage check** (if Oh My Zsh or similar is installed):
   - Diff framework-defined aliases against user-defined aliases, then count how many times each framework-only alias appears in `~/.zsh_history`.
   - Identify quiet defaults the framework provides (history persistence/sharing, completion menu, case-insensitive matching, Up/Down prefix history search, Home/End/Delete/Ctrl+arrow keybindings, `AUTO_CD`/`AUTO_PUSHD`, coloured `ls`/`man`, and any custom plugins living inside the framework directory such as `zsh-syntax-highlighting`) so the user knows what will be preserved natively.

---

## Phase 3: Report & Recommendations

Present a concise, bottom-line-first report before making any edits:

1. **Summary**: baseline startup times (non-interactive, agent interactive, human TTY, and time-to-first-prompt), human vs agent command volume, and whether any crash-causing overrides or leaks exist.
2. **Startup & prompt breakdown**: ranked list of slow init blocks and slow prompt modules with measured milliseconds.
3. **Actual agent impact**: separate session-start cost from per-command snapshot cost.
4. **POSIX overrides & leaks**: exact aliases found and crash/workaround counts from agent logs.
5. **Prioritised recommendations**, grouped by tradeoff:
   - **Zero-tradeoff wins**:
     - `touch ~/.hushlogin` on macOS if missing (eliminates `/usr/bin/login` ASL scan on new tabs).
     - `skip_global_compinit=1` in `~/.zshenv` on Linux if `/etc/zsh/zshrc` runs `compinit`.
     - Auto-refreshing init caches in `~/.cache/zsh/` (regenerated via `-nt` when the binary updates) for `brew shellenv`, `starship init zsh`, `zoxide init zsh`, and sanitised `mise activate zsh`.
     - Replacing subshell forks (`$(cat "$file")` → `$(<"$file")`, `$(uname -s)` → `$OSTYPE`, `$(mkcert -CAROOT)` → static path), removing duplicate `.zshenv`/`.zprofile`/`.zshrc` sources, and adding a zsh native `path=(...)` fast path for POSIX `PATH`-cleaning scripts.
     - Consolidating completions onto `fpath` before a single daily-cached `compinit` (lazy autoloading `#compdef` files and replacing `eval "$(<cli> autocomplete ...)"` with `#compdef` files).
     - Removing unused terminal integrations (e.g. iTerm2 shell integration when using another terminal) and dead paths.
   - **POSIX safety**: removing or TTY-gating aliases that shadow POSIX tools (`cat=batcat`, `ls=eza`, `du=dust`, slow `rm` wrappers).
   - **Lazy-loading version managers**: put shims or `current/bin` dirs directly on `PATH` (zero fork cost, works in every shell), and wrap the management command (`pyenv`, `sdk`, `nvm`) in a lazy-loading function.
   - **Human TTY vs agent split**: gate interactive-only UI behind a single TTY check:
     ```zsh
     _is_interactive_tty=0
     if [[ -t 0 && -t 1 && "${TERM:-dumb}" != "dumb" && -z "${CLAUDECODE-}" ]]; then
       _is_interactive_tty=1
     fi
     ```
     Gate prompts (`starship`), `zoxide`, completions, `compctl`, syntax highlighting, autosuggestions, and interactive hooks behind `_is_interactive_tty` (and `unset _is_interactive_tty` at the end of `.zshrc`).
   - **Optional framework & prompt tuning**: if history shows framework aliases are barely used, offer to replace the framework with native zsh defaults inside the TTY block; if `starship timings` shows slow runtime/cloud modules (e.g. `nodejs` via shims), offer to disable unused modules.

Ask which recommendations the user wants applied.

---

## Phase 4: Apply Changes Cleanly

Follow these implementation details when editing:

- **Keep tools on `PATH` unconditionally**: agents and non-interactive scripts must still find `python3`, `node`, `java`, `gradle`, `mvn`, `bun`, `go`, `cargo`, etc.
- **Auto-refreshing init cache pattern (zsh)**:
  ```zsh
  _cache="$HOME/.cache/zsh/starship-init.zsh"
  if [[ ! -r "$_cache" || "$_bin" -nt "$_cache" ]]; then
    mkdir -p "${_cache:h}"
    "$_bin" init zsh >| "$_cache"
  fi
  source "$_cache"
  unset _cache
  ```
  - For tools like `mise activate zsh` that emit a frozen `export PATH=...` and eager `_mise_hook --force`, strip those lines when generating the cache so `PATH` stays dynamic and `precmd`/`chpwd` hooks still run naturally (while `~/.local/share/mise/shims` in `.zshenv` covers commands before the first prompt).
- **POSIX-safe zsh fast path for shared `.sh` files** (e.g. `mise/shell.sh` sourced from `.zshenv` and bash):
  ```sh
  if [ -n "${ZSH_VERSION-}" ]; then
    eval 'typeset -U path; path=("$HOME/.local/share/mise/shims" ${path:#$HOME/.nvm/versions/node/*/bin}); export PATH'
  else
    # POSIX while-loop fallback for sh / bash
  fi
  ```
  Always verify shared `.sh` files with `sh -n`, `bash -n`, and `zsh -n`.
- **Lazy-load pattern (zsh)**:
  ```zsh
  export PYENV_ROOT="$HOME/.pyenv"
  export PATH="$PYENV_ROOT/shims:$PYENV_ROOT/bin:$PATH"
  pyenv() {
    unfunction pyenv
    eval "$(command pyenv init -)"
    pyenv "$@"
  }
  ```
  (In bash, use `unset -f <fn>` instead of `unfunction <fn>`.)
- **SDKMAN pattern**: export `JAVA_HOME="$SDKMAN_DIR/candidates/java/current"` (and `GRADLE_HOME` if installed) and add `"$SDKMAN_DIR"/candidates/*/current/bin` to `PATH` directly (use `(N)` nullglob in zsh, `[ -d ... ]` guard in bash), then lazy-load `sdk()`.
- **Lazy completion autoloading (`fpath`)**:
  - Put all completion directories (e.g. `~/.docker/completions`, `~/.zsh/completions`, CLI-specific dirs) on `fpath` **before** `compinit`.
  - If a completion file already checks `funcstack[1]` (self-autoloading `#compdef`), symlink it into `~/.zsh/completions/_<tool>`.
  - If a completion file only defines `_<tool>` and ends with `compdef _<tool> <tool>` (e.g. `~/.bun/_bun`), write a small autoload shim in `~/.zsh/completions/_<tool>`:
    ```zsh
    #compdef bun
    if [[ -s "$HOME/.bun/_bun" ]]; then
      source "$HOME/.bun/_bun"
      _bun "$@"
    fi
    ```
  - Delete stale `~/.zcompdump*` files so the next interactive shell rebuilds a clean cache.
- **Daily-cached `compinit` (zsh)** — use an array assignment so glob qualifiers expand without requiring `EXTENDED_GLOB` (never use `[[ -n ...(#q...) ]]`):
  ```zsh
  autoload -Uz compinit
  local -a _stale_zcompdump=("$HOME/.zcompdump"(N.mh+24))
  if [[ ! -f "$HOME/.zcompdump" ]] || (( ${#_stale_zcompdump} )); then
    compinit -d "$HOME/.zcompdump"
  else
    compinit -C -d "$HOME/.zcompdump"
  fi
  unset _stale_zcompdump
  ```
- **Native zsh defaults** (when replacing Oh My Zsh inside `_is_interactive_tty`):
  - **History** (critical — OMZ normally sets these):
    ```zsh
    HISTFILE="${HISTFILE:-$HOME/.zsh_history}"
    HISTSIZE=50000
    SAVEHIST=50000
    setopt EXTENDED_HISTORY HIST_EXPIRE_DUPS_FIRST HIST_IGNORE_DUPS HIST_IGNORE_SPACE HIST_VERIFY SHARE_HISTORY
    ```
  - Navigation: `setopt AUTO_CD AUTO_PUSHD PUSHD_IGNORE_DUPS PUSHD_MINUS`
  - Completions: `zstyle ':completion:*' matcher-list 'm:{a-z}={A-Za-z}'` and `zstyle ':completion:*' menu select`
  - Keybinds: `up-line-or-beginning-search` / `down-line-or-beginning-search` bound to `^[[A`/`^[[B` and `$terminfo[kcuu1]`/`$terminfo[kcud1]`, plus Home (`^[[H`), End (`^[[F`), Delete (`^[[3~`), Ctrl+Right (`^[[1;5C`), Ctrl+Left (`^[[1;5D`), Shift+Tab (`^[[Z`)
  - Actually-used aliases (TTY-only): e.g. `alias -- -='cd -'`, `alias ls='ls -G'` (macOS) or `alias ls='ls --color=auto'` (Linux), `ll`/`la`, `md='mkdir -p'`, and a standalone `LESS_TERMCAP_*` `man()` wrapper if replacing `colored-man-pages`.
  - Standalone plugins: if keeping `zsh-syntax-highlighting`, copy it out of the framework directory (e.g. `~/.zsh/plugins/`) or install via package manager, and source it at the **end** of `.zshrc` inside `_is_interactive_tty`.
- **Same TTY gate in bash**: `[ -t 0 ] && [ -t 1 ] && [ "${TERM:-dumb}" != "dumb" ] && [ -z "${CLAUDECODE-}" ]`.

---

## Phase 5: Verify & Report Before/After

1. **Syntax-check all edited files** (`zsh -n`, `bash -n`, and `sh -n` for shared POSIX scripts).
2. **Re-run the 5-run median benchmark** across:
   - `zsh -c exit` (non-interactive) and `zsh -l -c exit` (login)
   - `zsh -i -c exit` (non-TTY / agent) and `zsh -i -c exit` (PTY `TERM=dumb`)
   - `zsh -i -c exit` and `zsh -l -i -c exit` (human TTY `TERM=xterm-256color`)
   - Time-to-first-prompt in a PTY (both `$HOME` and a project repo)
   - `bash -i -c exit` (agent and human TTY)
3. **Verify behaviour**:
   - Zero errors or prompt warnings (e.g. Starship under `TERM=dumb`).
   - Standard POSIX commands resolve to real binaries (`whence -v cat ls grep`).
   - All dev tools resolve on `PATH` without eager init, and lazy-loaded functions (`pyenv --version`, `sdk version`, etc.) succeed on first call.
   - Human TTY still loads prompt, `zoxide`, completions (`$_comps[...]`), history settings, and syntax highlighting.
   - If a framework was removed, grep all rc files to confirm zero active references remain before telling the user it is safe to delete its directory.
4. **Report a before/after table** with median timings and alias/snapshot reductions.
5. **If committing to a dotfiles repo**: inspect `git diff` for any pre-existing secret lines (API keys, tokens) and exclude them from the commit. Never push without explicit approval.
