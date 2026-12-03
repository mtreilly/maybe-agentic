# Optional Frontend Stack Overlays

Load and assign an overlay **only** when Phase 0 confirms that stack is present in the target repository.

## React / Next.js / TanStack Overlay

Hunt for these React ecosystem defects:
- **`useEffect` anti-patterns:** Fetching data in `useEffect` without cleanup/abort (causing race conditions and waterfalls), or chaining effects to synchronize derived state instead of computing during render.
- **RSC vs. Client Component boundary leaks (Next.js / App Router):** Marking high-level layouts `'use client'` unnecessarily, passing huge unprojected objects across the server→client serialization boundary, or importing heavy/server-only modules into client chunks.
- **Cache & query hygiene (TanStack Query / SWR):** Missing parameters in `queryKey` causing cross-tenant or cross-filter cache collisions, blanket `invalidateQueries()` causing request storms, or mutating cached objects in place.
- **List identity & Suspense boundaries:** Using array index as `key` on reorderable/filterable/editable lists (corrupting child input state), or missing route/widget `Suspense` + `ErrorBoundary` pairs so one slow or failing query blocks or crashes the whole view.
- **Stale closures & referential churn:** Unstable inline callbacks/objects passed into memoized heavy subtrees or effect dependency arrays causing infinite re-fetches.

## Tailwind / CSS Architecture Overlay

Hunt for these styling-system defects:
- **Dynamic class purging bugs:** Constructing Tailwind utility names dynamically via string interpolation (`bg-${color}-500`, `grid-cols-${n}`) that fail to emit in production builds.
- **Stacking-context & z-index sprawl:** Ad-hoc `z-[9999]` escalations without a defined semantic z-index scale or `isolation: isolate` boundaries, causing tooltips/dropdowns/modals to clip behind sibling panels.
- **Expensive transitions & layout animations:** Using `transition-all` or animating `width`/`height`/`top`/`left`/`margin` instead of compositor-only `transform` and `opacity`; missing `prefers-reduced-motion` fallbacks.
- **Hardcoded dark-mode & physical directions:** Raw color literals bypassing semantic CSS variables / `prefers-color-scheme`, or `ml-`/`mr-`/`left-`/`right-` where `ms-`/`me-`/`start-`/`end-` are needed for RTL.

## Vanilla JS / HTMX / Server-Fragment Overlay

Hunt for these server-fragment & vanilla DOM defects:
- **Destructive `innerHTML` poll swaps:** Replacing whole container HTML on background polling without deferring active armed/confirmation buttons, preserving scroll offsets, keeping open `<details>` disclosures, protecting in-progress form inputs, or restoring keyboard focus—and placing `#action-status` banners *inside* the swapped fragment so refreshes wipe completion feedback.
- **HTML injection via template strings:** Interpolating server/user values into `innerHTML` instead of `textContent`, `createElement`, or server-escaped templates.
- **Listener duplication & leak traps:** Re-attaching listeners inside re-rendered fragments instead of delegating once on a stable container, or omitting `AbortController` when switching views/streams.

## Electron / Tauri / Mobile WebView Overlay

Hunt for these desktop & WebView shell defects:
- **IPC & preload over-exposure:** Enabling `nodeIntegration`, disabling `contextIsolation`, or exposing raw `ipcRenderer` / filesystem / shell primitives to untrusted web origins instead of narrow, schema-validated preload commands.
- **Deep-link, protocol & navigation escapes:** Opening external URLs inside the privileged app window instead of `shell.openExternal` (with scheme allowlist `https:` only), or trusting custom-scheme deep-link parameters without validation.
- **Suspend, wake & viewport resilience:** Ignoring OS sleep/wake or background-tab suspension on SSE/WebSocket streams, missing safe-area insets (`env(safe-area-inset-*)`), or relying on hover-only affordances on touch WebViews.
