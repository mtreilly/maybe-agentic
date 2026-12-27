# Blood Static Dev-Hygiene Gate Blueprint

Encode dev-loop rules as a zero-dependency `<100ms` static checker (e.g. `scripts/check-dev-hygiene.mjs`) wired into every `Makefile` tier and CI job. Always include a `--self-test` mode that creates a temp fixture directory, verifies a clean fixture produces 0 findings, and verifies synthetic violations trigger every rule.

## The 8 Core Rules

| Rule ID | What It Checks | Why It Matters |
|---|---|---|
| `no-full-lto-in-dev` | Fails if dev `Makefile` targets (`dev`, `check`, `smoke`, `targeted`, `watch`, `wasm-dev`) or watch scripts pass `--lto full` or invoke `wasm-opt`. | Prevents `10s–16s` full-LTO linker stalls from creeping back into the inner loop. |
| `no-ephemeral-blood-db` | Fails if inner-loop scripts or `Makefile` place `BLOOD_DB` inside a `mktemp`/`$STAGE` dir deleted on exit or hardcode ad-hoc `/tmp/blood-db-*`. | Eliminates `64×` cold-DB stalls and gigabytes of orphaned `/tmp` stores. |
| `no-file-level-blood-test` | Fails if `Makefile` or `scripts/*.sh` pass `.blood` file paths to `blood test` instead of package directories (`pkg/<name>`). | Avoids Blood's `5×` slower file-level call-graph reachability scan (`5.7s` vs `1.0s`). |
| `no-vm-engine-on-sim-pkgs` | Fails if `Makefile`, `scripts/*.sh`, or `.github/workflows/*.yml` pass `--engine vm` or `BLOOD_TEST_VM=1` on workspace or simulation packages. | Prevents `66s+` runs and VM fuel trap 7 failures on compute-heavy suites. |
| `tag-uncacheable-tests` | Scans **all** `pkg/**/*.blood` files (not only `*_tests.blood`) for `test "..."` declarations. Requires `@tag("fuzz")` on `(seed: u64)` tests and `@tag("uncached")` (or `@tag("fuzz")`) on tests using any declared `extern service`, `std.perf.now_ns`, `fork {`, or timed bench helpers. | Keeps `blood test --skip-tag fuzz,uncached` at 100% verdict cache (`~0.05s` repeat). |
| `no-lint-allowlist-regressions` | Verifies `blood-lint.json` parses cleanly and keeps `"allow": []`. | Stops silent lint suppressions from accumulating. |
| `e2e-flags-present` | Verifies E2E runners retain targeted filtering (`--scenes` / `--filter`) and `--concurrency` flags. | Keeps `make targeted` fast (`3–13s`). |
| `agents-docs-sync` | Verifies `AGENTS.md` documents the `Makefile` tiers (`make dev`, `smoke`, `targeted`, `pre-push`) and the hygiene gate script. | Prevents agent instructions from drifting out of sync with build tooling. |

## Parser Pitfalls to Avoid When Writing the Checker

1. **Do NOT parse an entire `Makefile` as shell code.** Inline `define ... endef` blocks (e.g. embedded JS or Python) contain quotes/apostrophes that corrupt shell quote tracking for all recipes below them. Parse Make recipes independently, skipping `define ... endef`.
2. **Tokenise before matching the executable.** Plain regexes miss quoted executables (`"$(BLOOD)" test ...`, `"./scripts/blood.sh" test ...`), Make prefixes (`@`, `-`, `+`), YAML `- run:` prefixes, `env`/`exec`/`time` wrappers, and global flags before `test` (`--self-profile`, `--db DIR`). Tokenise with quote handling and scan tokens for the `blood`/`$(BLOOD)` executable followed by `test`.
3. **Join `\`-newline continuations** while preserving the starting 1-based line number for diagnostics.
4. **Strip `//` comments and string literals** before checking Blood test bodies for `provide { ... }`, `std.perf.now_ns`, or `fork {` so comments/strings never cause false positives.
5. **Scan every `pkg/**/*.blood` file for `test "` declarations**, not just `*_tests.blood` — fuzz or integration tests often live in non-`*_tests.blood` files (like `diff_exports.blood`).
