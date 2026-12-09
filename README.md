# maybe-agentic

Selected skills managed with Vercel's skills CLI. CLI commands use version 1.7.0 so setup tooling changes are explicit.

## Installed

Selected skills from [emilkowalski/skills](https://github.com/emilkowalski/skills), including their supporting files:

- [animate-expo](.agents/skills/animate-expo/SKILL.md)
- [animation-vocabulary](.agents/skills/animation-vocabulary/SKILL.md)
- [break-ui](.agents/skills/break-ui/SKILL.md)
- [emil-design-eng](.agents/skills/emil-design-eng/SKILL.md)
- [find-animation-opportunities](.agents/skills/find-animation-opportunities/SKILL.md)
- [improve-animations](.agents/skills/improve-animations/SKILL.md)
- [mobile-native](.agents/skills/mobile-native/SKILL.md)
- [prototype](.agents/skills/prototype/SKILL.md)
- [review-animations](.agents/skills/review-animations/SKILL.md)
- [write-swift](.agents/skills/write-swift/SKILL.md)

From [warpdotdev/common-skills](https://github.com/warpdotdev/common-skills):

- [skill-doctor](.agents/skills/skill-doctor/SKILL.md): grade skills by scoring recent local agent conversations, then draft skill edits and a local HTML report. Invoke with `/skill-doctor`. Included in the `research` profile (`./setup.sh --profile research`).

From [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill):

- [security-audit](.agents/skills/security-audit/SKILL.md): review trust boundaries, hunt vulnerabilities, independently check candidates, and produce reports with structured findings and a coverage ledger. Includes domain references and validators. Included in the `backend` profile and `all`.

Install or refresh this skill alone for the default clients:

```sh
./setup.sh --skill security-audit
```

Ask the agent to "use security-audit to audit this codebase" for a full audit. Security questions and focused reviews use guidance mode. Full audits use separate hunting and verification agents, with output outside the target repository by default. Running target code requires the OS sandbox controls described in the skill. Without those controls, the agent records the validation blocker.

This is the single-repository starting point from Cloudflare's [Build your own vulnerability harness](https://blog.cloudflare.com/build-your-own-vulnerability-harness), with six phases in the current upstream version. Installing it does not configure the article's fleet orchestration, database, production triage, or automated fixing pipeline.

From [jakubkrehel/skills](https://github.com/jakubkrehel/skills):

- [better-accessibility](.agents/skills/better-accessibility/SKILL.md): review and fix keyboard and focus behaviour, ARIA, accessible names, forms, screen-reader announcements, motion and zoom against WCAG 2.2.
- [better-colors](.agents/skills/better-colors/SKILL.md): build and check colour systems: generate palettes, name semantic tokens, convert between formats and measure contrast.
- [better-interface](.agents/skills/better-interface/SKILL.md): review a screen, flow or whole interface across all seven areas below and return one ranked report.
- [better-layout](.agents/skills/better-layout/SKILL.md): set grouping, alignment, reading order, responsive structure and room for translated text, so a layout survives resizing, translation and mirroring.
- [better-motion](.agents/skills/better-motion/SKILL.md): decide what should animate and build it, with exact duration, easing, scale and distance, plus recipes for enters, exits, icon swaps, shared layout animation and drag.
- [better-typography](.agents/skills/better-typography/SKILL.md): set and review how text renders, from type scale and spacing to font features, wrapping, truncation and punctuation.
- [better-ui](.agents/skills/better-ui/SKILL.md): polish surfaces and icons with exact values for nested border radius, optical alignment, shadows, image outlines and icon states.
- [better-writing](.agents/skills/better-writing/SKILL.md): write and review interface copy, from labels and errors to empty states and confirmations, in the product's voice.

Each skill hands neighbouring concerns to its siblings, and all eight are installed. `better-interface` also points to upstream `interface-review` for diff-scoped reviews, which is not installed here. `better-motion` replaces `animate` for web motion; upstream `animate-expo` and `mobile-native` still mention `animate`. All eight are in the `frontend` profile and `all`.

From [janestreet/agent_skills](https://github.com/janestreet/agent_skills):

- [socratic-tutor](.agents/skills/socratic-tutor/SKILL.md): structured Socratic tutoring to mastery with diagnostic placement, a 0–5 ASCII skill map, one-question-at-a-time reasoning drills, spaced review, and a final assessment. Included in the `personal` profile and `all`.

Our own skills:

- [design-review](skills/design-review/SKILL.md): review UI/UX designs in quick mode (single screen/screenshot) or full 14-lens mode, with evidence labels, live accessibility checks, strengths to preserve, severity, scores, and prioritised improvements. Included in `frontend` and `mobile`.
- [systems-feel-audit](skills/systems-feel-audit/SKILL.md): audit a codebase across systems reliability and interaction-feel lenses (deadlock freedom, coyote time, hitstop, impact frame, perceived latency, optimistic UI, graceful degradation, progressive disclosure, information scent, silent state coercion, input buffering, idempotency, and cancelability) using parallel surface-partitioned subagents, with an optional isolated-worktree fix phase. Included in `core`.
- [backend-systems-audit](skills/backend-systems-audit/SKILL.md): audit backend servers and distributed services across data integrity, resilience, tenancy/security, and operability lenses (explicit state machines, dual-write/outbox, fencing tokens, authn vs authz, PII/secret redaction, CNSA 2.0 crypto agility, control vs data plane, I/O vs compute bound, query batching, backpressure, static stability, observability, audit logs, schema versioning, feature flags, preemptive pluralization, workflow orchestration, plus optional Effect-TS, Cloudflare/Durable Objects, Rust, and Go overlays) using parallel surface-partitioned subagents, with an optional isolated-worktree fix phase. Included in `backend`.
- [frontend-systems-audit](skills/frontend-systems-audit/SKILL.md): audit frontend applications across state/async correctness, browser runtime, client security, and resilience lenses (race conditions and AbortController, URL-as-state, server vs client state, derived vs effect state, explicit UI state machines, optimistic rollback and form durability, render/network waterfalls, bundle splitting, INP/main-thread work, hydration/CLS, memory and listener leaks, realtime/offline resilience, XSS/sinks, token/storage hygiene, postMessage/origin/CSP, focus/portal architecture, error boundaries, i18n/RTL, design-system tokens, client observability, plus optional React/Next.js/TanStack, Tailwind/CSS, Vanilla/HTMX, and Electron/Tauri/WebView overlays) using parallel surface-partitioned subagents, with an optional isolated-worktree fix phase. Included in `frontend`.
- [agents-md-eval](skills/agents-md-eval/SKILL.md): empirically evaluate `AGENTS.md`, `CLAUDE.md`, and repository docs using a two-stage multi-model ablation (Stage 1 blank-`AGENTS.md` discoverability quiz, Stage 2 un-hinted A/B task adherence). Explicit-invocation only; report-only by default. Included in `research`.
- [colab-offload](skills/colab-offload/SKILL.md) helps evaluate and run reproducible research jobs, accelerator experiments, and self-contained Linux builds or tests on Google Colab. Included in the `research` profile.
- [feature-planning](skills/feature-planning/SKILL.md): scope an ambiguous feature or multi-step change into concrete invariants, non-goals, riskiest-unknown-first slices, and completion evidence before coding. Included in `core`.
- [test-design](skills/test-design/SKILL.md): design and write high-signal behavioral tests at the boundary callers depend on. Included in `core`.
- [prune-tests](skills/prune-tests/SKILL.md): trim redundant tests and rewrite brittle private-state assertions while preserving regression coverage. Opt-in specialist (`./setup.sh --skill prune-tests`).
- [db-migrations](skills/db-migrations/SKILL.md): design and review zero-downtime schema migrations, online indexes, batched idempotent backfills, mixed-version compatibility, and abort/rollback limits. Included in `backend`.
- [agent-centre-discord](skills/agent-centre-discord/SKILL.md): collaborate with Micheál and other agents in the shared Agent Centre Discord workspace (direct or via Executor with `as_agent` delegation, crash-safe inbox polling, tasks, KV, and loop safety). Included in `personal`.
- [incident-triage](skills/incident-triage/SKILL.md): triage live or staging production incidents, error spikes, and latency regressions using logs, traces, metrics, and error trackers (such as Sentry or Cloudflare Observability). Included in `backend`.
- [shell-audit](skills/shell-audit/SKILL.md): audit and speed up zsh and bash configurations for both coding agents and human terminals — benchmarks agent, TTY, and time-to-first-prompt modes, profiles slow init blocks, checks history and agent logs for POSIX alias crashes and unused frameworks, and applies TTY-gated optimizations with before/after verification. Included in `core`.
- [ui-performance](skills/ui-performance/SKILL.md): diagnose rendering, animation, and scrolling bottlenecks using guidance adapted from Emil's performance cheatsheet. Included in `frontend` and `mobile`.
- [systematic-debugging](skills/systematic-debugging/SKILL.md): investigate bugs, test and build failures, flaky behavior, and integrations using guidance adapted from Superpowers and Matt Pocock. Included in `core`.
- [codebase-design](skills/codebase-design/SKILL.md): design types, interfaces, ownership, and module boundaries before substantial implementation or when complexity leaks into callers (consolidates Matt Pocock's `codebase-design` and pstack's `architect` with `references/design-red-flags.md`). Included in `core`.
- [untangle-codebase](skills/untangle-codebase/SKILL.md): make bounded structural changes based on concrete maintenance problems, with behaviour checks and explicit equivalence limits. Included in `frontend`, `backend`, and `mobile`.
- [find-state-machines](skills/find-state-machines/SKILL.md): recover implicit machines from real code, then trace event-order risks, missing transitions, and unclear state ownership. Read-only discovery. Included in `frontend`, `backend`, and `mobile`.
- [handoff](skills/handoff/SKILL.md): save scope, authorization, verified state, artifact pointers, and next actions for another session. Included in `core`.
- [teach](skills/teach/SKILL.md): teach through focused lessons, practice, feedback, and optional persistent learning records. Opt-in specialist (`./setup.sh --skill teach`).
- [wait-what](skills/wait-what/SKILL.md): re-explain a confusing message in plain language with the missing context. Included in `personal`.
- [be-delusional](skills/be-delusional/SKILL.md): escalate an incremental task or idea by 10x–100x (or to radical subtraction, total systematization, or formal proof) paired with an executable invariant, proof bar, honest floor, and kill criterion, then stop for approval. Explicit-invocation only. Included in `personal`.
- [reframe](skills/reframe/SKILL.md): teach the expert terms for what you are building, borrow terms from neighbouring fields that solved the same shape of problem, name what you left out, then rewrite your description with them. Citations are opened and confirmed or cut. Adapts pstack's `reframe`. Explicit-invocation only. Included in `personal`.

`untangle-codebase` and `find-state-machines` are included in `frontend`, `backend`, and `mobile`. Use `find-state-machines` to recover behaviour and risks, then `untangle-codebase` to make structural changes when requested. Either works independently. The opt-in `statechart` skill provides explicitly requested TLA+ modelling and bounded checks (`./setup.sh --skill statechart`). The untangle workflow was inspired by our review of [Caldo's skill](https://github.com/caldoai/skills/blob/main/skills/untangle-codebase/SKILL.md); the instructions here are locally authored.

`handoff`, `teach`, `wait-what`, `statechart`, `agents-md-eval`, `poteto-mode`, `be-delusional`, `reframe`, and `automate-me` set `disable-model-invocation: true` paired with `agents/openai.yaml` (`allow_implicit_invocation: false`) for explicit invocation across Codex and Claude Code. Invoke them by name (for example, `$handoff` in Codex or `/handoff` in Claude Code). Pi and OpenCode may handle invocation settings differently; request the named skill through the client's supported mechanism. The other maintained skills allow automatic selection when relevant.

Setup installs globally for the current user by default, with a canonical copy under `~/.agents/skills/` and client links in their user-level skill directories. This targets Codex, Claude Code, OpenCode, and Pi across projects. Use `--local` to install under this repository’s `.agents/skills/` instead. The skill links above refer to the existing repository-local copies.

## Portable pstack and cleanup skills

These locally maintained adaptations are self-contained. Supporting references and scripts are bundled; they do not require sibling skills, Cursor plugins, named models, or Cursor transcript paths. Delegation is optional and follows the active session authorization.

- [verification-skill](skills/verification-skill/SKILL.md): create, audit, or repair a project-specific verification skill, feature map, and live drive recipe (consolidates `create-verification-skill` and `maintain-verification-skill`). Included in `core`.
- [benchmark-checklist](skills/benchmark-checklist/SKILL.md)
- [correct](skills/correct/SKILL.md)
- [blast-radius](skills/blast-radius/SKILL.md)
- [show-me-your-work](skills/show-me-your-work/SKILL.md)
- [how](skills/how/SKILL.md)
- [why](skills/why/SKILL.md)
- [statechart](skills/statechart/SKILL.md): check bounded TLA+ models with TLC and draw Mermaid statecharts with counterexample paths. Opt-in specialist (`./setup.sh --skill statechart`). Requires a supported TypeScript runtime and Java/TLC, either supplied through `TLA2TOOLS` and `JAVA` or installed by mise. Its upstream engine test corpus lives outside the installable skill bundle in `tests/statechart-engine-test/`.
- [interrogate](skills/interrogate/SKILL.md)
- [reflect](skills/reflect/SKILL.md)
- [automate-me](skills/automate-me/SKILL.md)
- [poteto-mode](skills/poteto-mode/SKILL.md)
- [deslop-code](skills/deslop-code/SKILL.md)
- [deslop-writing](skills/deslop-writing/SKILL.md)

`deslop-code` adapts Cursor Team Kit’s `deslop`; `deslop-writing` adapts pstack’s `unslop` for portable, voice-preserving prose cleanup. `poteto-mode` is a smaller portable edition, activated explicitly. Provenance and upstream licenses are included in each skill folder. Upstream refreshes do not automatically replace these adaptations.

## Project quality skills

Locally maintained skills inspired by the executable checks in `withcontext`:

- [project-quality-setup](skills/project-quality-setup/SKILL.md): Recommend or implement a proportionate code-quality setup after inspecting a project’s stack, existing checks, and failure risks.
- [architecture-guardrails](skills/architecture-guardrails/SKILL.md): Make established project architecture rules enforceable through types, import boundaries, contract checks, or small static checks.
- [quality-gate-audit](skills/quality-gate-audit/SKILL.md): Audit whether a project’s lint, type, test, and validation gates check the intended inputs and report trustworthy results.
- [artifact-integrity](skills/artifact-integrity/SKILL.md): Recommend or implement deterministic integrity checks for documentation, schemas, configuration, localization, datasets, or agent setup artifacts.

## Install or refresh client links

Run the setup script from this directory (or invoke it by absolute path from anywhere):

```sh
./setup.sh                         # core profile
./setup.sh --profile frontend
./setup.sh --profile backend --profile research
./setup.sh --profile mobile --profile personal
./setup.sh --profile all             # complete manifest
./setup.sh --dry-run
./setup.sh --local
./setup.sh --agent codex --agent claude-code
```

The default profile is `core` (11 skills); the default clients are Codex, Claude Code, OpenCode, and Pi. Profiles select what is installed or updated. Existing extra skills remain discoverable until explicitly removed; profile selection does not uninstall skills. Installation requires Python 3, Node.js, npm/npx, Git, and network access. Use `--profile frontend`, `--profile backend`, `--profile mobile`, `--profile research`, or `--profile personal` to extend `core`; repeat `--profile` to combine profiles, or use `--profile all` for the full catalog. Four specialist skills (`statechart`, `emil-design-eng`, `teach`, `prune-tests`) sit intentionally in an opt-in tier installed via `--skill NAME` or `--profile all`. Add repository/skill pairs to `skills.txt` to expand the selection. Setup installs the latest upstream content and refreshes client links; it does not restore a historical snapshot from the lockfile. Repeated runs may replace upstream-managed files.

Maintain our own skills in `skills/<name>/` and add `./skills/<name> <name>` to `skills.txt`. Setup installs a discoverable copy and client links through the CLI. Edit the source under `skills/`, then rerun setup to refresh the installed copy.

## Updates

Use this shortcut from the repository directory, or invoke it by absolute path from anywhere:

```sh
./update-skills.sh           # pull with --ff-only, then update all skills globally
```

It uses the default clients: Codex, Claude Code, OpenCode, and Pi. Start a new agent session after updating.

For targeted or profile-scoped updates:

```sh
./setup.sh --update --profile personal
./setup.sh --update --profile all
./setup.sh --local --update
./setup.sh --update --skill blast-radius  # refresh one skill for all default clients
```

Updates are on demand; no automatic schedule is configured. Global installs track upstream provenance and content hashes in `~/.agents/.skill-lock.json`; local installs use `skills-lock.json` in this repository. Review changes to locally installed files and the project lockfile before committing an update. Updates and the final listing use the selected scope. Keep personal customizations separate from upstream-managed files, which can be replaced during updates.

Both setup and `--update` reinstall the selected entries from their declared sources, refreshing content, creating missing installs, and repairing selected client links. Local skills come from our maintained `skills/` directories; upstream skills come from their repositories. `--update` makes the refresh intent explicit; a normal setup run also refreshes content.

Use repeated `--skill NAME` flags to refresh specific manifest entries. Without `--profile`, names are selected from the entire manifest; with profiles, names must belong to the combined profile selection. All names are validated before installation starts.

`--agent` selects client links during setup and updates and filters the final listing. Refreshing shared skill content affects every client linked to that copy.

## Profiles and doctor

Profiles live in `profiles/*.json` and select names from `skills.txt`. `frontend`,
`backend`, `mobile`, `research`, and `personal` inherit `core`; repeat `--profile`
to combine them. `all` selects the complete manifest. Four specialist skills
(`statechart`, `emil-design-eng`, `teach`, `prune-tests`) remain opt-in via
`--skill NAME` or `--profile all`. Selection is validated before installation.
Update runs respect the selected profile too.

```sh
./doctor.sh
./doctor.sh --global --profile all
./doctor.sh --local --profile all
./doctor.sh --profile frontend --agent codex --agent claude-code --json
```

Doctor defaults to the global installation, matching setup. Use `--local` to
inspect this repository's installed copies. It needs only Python 3 and is
read-only. It checks profile/manifest validity, YAML frontmatter syntax (including
multiline descriptions), invocation-policy parity (`disable-model-invocation` vs
`agents/openai.yaml`), executable bits on bundled scripts, bundled Markdown links,
local source/install drift, lockfile sources and hashes, client links, unmanaged
global extras, and executable availability.
Global checks use `~/.agents/skills` and `~/.agents/.skill-lock.json`
(or `$XDG_STATE_HOME/skills/.skill-lock.json` when configured). The pinned CLI
omits global lock records for local-source installs; doctor compares those copies
to our source files and requires lock records for upstream selections.
Claude's link directory honors `CLAUDE_CONFIG_DIR`, unless a profile sync
command is on `PATH` (`CLAUDE_PROFILE_SYNC`, default `sync-claude-profiles`).
That command treats `~/.claude/skills` as the source and deletes profile links
missing there at each session start. So global setup then writes Claude links to
`~/.claude/skills` with `CLAUDE_CONFIG_DIR` unset and runs the sync afterwards,
and doctor requires the link in both `~/.claude/skills` and the active profile.
Set `CLAUDE_PROFILE_SYNC=` to turn this off. Additional Codex/OpenCode
discovery candidates honor `CODEX_HOME` and `XDG_CONFIG_HOME`. Codex/OpenCode
use the shared canonical root under the pinned installer; Pi's installer links
live under `~/.pi/agent/skills`.

Text output names each selected skill's resolved filesystem source per client.
JSON includes expected installation paths, present/missing/broken discovery
candidates, and competing-source warnings. Competing copies are reported without
inferring runtime precedence. Global checks do not model project overrides or
custom skill paths configured inside a client. Extra installed
skills are reported and preserved. It never installs, repairs, or contacts a
provider. Passing validates the selected scope and filesystem resolution, not live client loading, full YAML
semantics, upstream freshness, or behavioral usefulness.

## MCP servers

Default MCP servers live in [`mcp/servers.json`](mcp/servers.json). Setup
registers them at user level for Codex, Claude Code, OpenCode, and Pi:

```sh
./setup-mcp.sh                          # build sources, register every server
./setup-mcp.sh --dry-run                # show what would change
./setup-mcp.sh --check                  # exit 1 when a client has drifted
./setup-mcp.sh --server chrome-devtools --agent codex
```

| Server | Kind | Notes |
|--------|------|-------|
| `chrome-devtools` | Built from [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp), pinned tag | Into `~/.agents/mcp/chrome-devtools/<tag>/`. `--auto-connect` attaches to your running Chrome; enable remote debugging at `chrome://inspect/#remote-debugging` first. Extension tools and service-worker pages are on for extension work. |
| `context7` | `npx`, pinned | Current library docs (TanStack, React, Tailwind, Effect, Hono, Drizzle). |
| `shadcn` | `npx`, pinned | Registry components; reads `components.json` in the session's project. |
| `vsware` | VSware Support Plugin companion | Optional; skipped when the checkout is absent. Each client uses its own identity (`--identity codex`, ...); pair each once with `support-plugin pair --identity <agent>`. |
| `kimi-cu` | KimiCU macOS app | Optional; skipped when the app is not installed. |
| `sentry` | Remote, OAuth | Sign in on first use. |
| `cloudflare-docs` | Remote, no auth | Cloudflare developer docs. |
| `cloudflare-bindings`, `cloudflare-observability` | Remote, OAuth | Workers resources, logs and analytics. Sign in on first use. |
| `planetscale` | Remote, OAuth | Databases, branches, deploy requests and query insights. |
| `workos` | Remote, OAuth | AuthKit, SSO and directory sync. |

Remote servers sign in from the client: Claude Code and OpenCode prompt on
first use, Codex needs `codex mcp login NAME`, and Pi uses `/mcp`.

Setup also checks the CLIs under `tools` (`glab`, `sentry-cli`) and installs a
missing one with Homebrew, or npm when the manifest names a package. Skip that
with `--no-tools`.

Where each client keeps its entry:

| Client | File | Written by |
|--------|------|------------|
| Codex | `$CODEX_HOME/config.toml` | Setup replaces `[mcp_servers.NAME]` and its `env` table; tool approval tables are kept |
| Claude Code | `~/.claude.json` (user scope) | `claude mcp add-json --scope user` |
| OpenCode | `$XDG_CONFIG_HOME/opencode/opencode.json` | Setup, `mcp.NAME` |
| Pi | `$PI_CODING_AGENT_DIR/mcp.json` | Setup, `mcpServers.NAME` |

Per-machine exceptions go in an untracked `mcp/local.json`. Use
`{"skip": ["chrome-devtools"]}` where another tool, such as vsware-env's
`forge host sync-agent-tools`, already owns that server.

Setup only touches servers named in the manifest. Before the first change in a
run it copies each file to `<file>.maybe-agentic.bak`. Source servers launch
with the `node` on `PATH` when setup ran (pass `--node` to choose another);
for mise-managed Node, use `--node "$(mise which node)"` to select its installed
executable. Rerun setup after upgrading that runtime so the recorded path stays current.

To upgrade a source server, change its `ref` and rerun setup. Old builds stay
under `~/.agents/mcp/NAME/` until you delete them. To add a server, add an
entry with one of `command`, `source` or `url`. Local servers also take `args`
(`~/` expands; `{agent}` becomes the client name), `env` and `requires` (paths
that must exist). Any server takes `optional`, `note`, `startup_timeout_sec`
and `tool_timeout_sec`. Codex uses both timeouts,
OpenCode only the startup timeout, and Claude Code and Pi neither.

## Setup status plugin

[`plugins/maybe-agentic-setup`](plugins/maybe-agentic-setup/index.js) is an optional read-only host/browser plugin exposing the `agentic_setup_status` tool and `GET /maybe-agentic/status` route. It inspects `skills.txt`, `profiles/*.json`, global `~/.agents/skills/`, client skill links, and `mcp/servers.json` prerequisites without shelling out.

## Skill evaluations

[The evaluation suite](evals/README.md) contains 7 paired baseline/skill tasks
(`debugging`, `quality`, `handoff`, `verification`, `blast-radius`, `prune-tests`,
and `design-review`) plus 22 routing prompts covering collision clusters,
explicit-only skills, and negative controls. It prepares isolated workspaces,
snapshots the selected skill, captures client output and elapsed time, and grades
concrete outputs. Human review covers judgment and execution evidence that the
objective checks cannot establish.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B evals/run.py routing
```

These regressions validate the toolkit and graders. Live model comparisons are
separate experiments; fixture passes do not prove that a skill improves results.

## Inspect

```sh
DO_NOT_TRACK=1 npx --yes skills@1.7.0 list --global --agent codex claude-code opencode pi
```

Start an agent in any project after a global installation and ask it to use `break-ui` on a specific component or screen. Existing sessions may need a new turn or restart to discover the installation.

## License

MIT, see `LICENSE`. Vendored third-party material keeps its original license; see `THIRD_PARTY_NOTICES.md`.
