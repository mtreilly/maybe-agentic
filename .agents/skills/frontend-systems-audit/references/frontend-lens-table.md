# Frontend Systems Lens Table

Translate each frontend-engineering lens into concrete code-level defect signatures so research subagents hunt real runtime, state, security, and architectural failures instead of vague visual feedback.

## 1. State, Data Flow & Async Correctness

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Race conditions & out-of-order responses** | Async fetches in search, tab switch, pagination, or autocomplete missing `AbortController` or monotonic request-ID guards so a slower earlier response overwrites a newer one. |
| **URL as state & deep-linkability** | Filters, active tab, sort order, pagination cursor, or shareable drawer/modal state trapped in ephemeral component state instead of URL search params / router state (breaking refresh, Back button, and link sharing). |
| **Server state vs. client state** | Copying fetched API payloads into Redux/Zustand/`useState` and hand-syncing mutations instead of owning cache lifecycle, deduplication, staleness, and invalidation cleanly. |
| **Derived state vs. effect synchronization** | `useEffect`/watcher chains syncing state A → state B (causing extra render passes, visible flicker, stale intermediate frames, or accidental loops) when the value can be derived during render. |
| **Explicit UI state machines** | Boolean flag soup (`isLoading && !error && items.length === 0`) permitting impossible screens (flashing "Empty" before load starts, showing stale error banner over fresh data, or double-open transitions). |
| **Optimistic mutation & form durability** | Missing double-submit disable/idempotency guards, missing rollback on mutation failure, background refetches clobbering unsaved user input, or multi-field forms lacking dirty-leave/draft protection. |

## 2. Browser Runtime, Loading & Performance Architecture

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Network & render waterfalls** | Sequential fetch-on-render chains (parent fetches → renders child → child fetches), un-preloaded LCP images/fonts, or barrel-file (`index.ts`) re-export cascades defeating tree-shaking. |
| **Bundle & code-splitting discipline** | Heavy libraries (charts, rich-text/code editors, PDF/CSV/crypto, full icon/date packs) eagerly imported into the root entry chunk instead of lazy route or interaction-triggered chunks. |
| **Main-thread / INP responsiveness** | Synchronous >50ms work on keystroke/click (large array sort/filter, JSON/Markdown parsing, regex backtracking), layout thrashing (interleaved DOM reads like `getBoundingClientRect` and writes in loops), or un-virtualized multi-thousand-row lists/tables. |
| **Hydration, CLS & theme stability** | SSR/client hydration mismatches (`Date.now()`, `Math.random()`, `window`, locale/timezone branching during initial render), unsized images/embeds/skeletons shifting layout (CLS), or theme flash on initial paint (FOUC). |
| **Memory, listener & subscription leaks** | Uncleaned `EventSource`, `WebSocket`, `ResizeObserver`, `IntersectionObserver`, `setInterval`/`setTimeout`, or `window`/`document` listeners on unmount; unbounded client-side `Map`/cache growth; detached DOM references. |
| **Realtime & offline resilience** | SSE/WebSocket streams dying permanently on a single `onerror` or instant `document.hidden` tab switch without grace window or exponential backoff, losing scroll/log buffers on reconnect, or failing silently offline. |

## 3. Client Security, Privacy & Isolation

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **XSS & unsafe HTML/URL sinks** | `dangerouslySetInnerHTML`, `innerHTML`, `outerHTML`, `document.write`, unvalidated `href`/`src` allowing `javascript:`/`data:` URIs, unsanitized Markdown/SVG rendering, or dynamic template injection. |
| **Token, secret & storage hygiene** | Long-lived auth/refresh tokens stored in `localStorage`, server secrets accidentally exposed via `VITE_*`/`NEXT_PUBLIC_*`/`REACT_APP_*` env prefixes, or tenant/user PII left in `localStorage`/`IndexedDB`/service-worker caches after logout or account switch. |
| **Origin, redirect & third-party boundaries** | `window.addEventListener("message", ...)` handlers missing strict `event.origin` verification, open redirects via unvalidated `returnTo`/`next` query params, third-party iframes/scripts missing `sandbox`/SRI/CSP hardening. |
| **Client-only authz illusion** | Hiding routes or buttons in UI without handling server `403` refusals cleanly or assuming UI guards enforce tenant/billing/role boundaries. |

## 4. Accessibility Architecture, I18n, Resilience & Design-System Hygiene

| Lens | Concrete Defect Signatures to Hunt |
| --- | --- |
| **Focus, keyboard & portal architecture** | Modals/drawers/popovers missing focus trap, `Escape` dismiss, or focus restoration to trigger; background DOM refreshes or row deletions dropping keyboard focus to `<body>`; clickable `<div>`/`<span>` missing keyboard activation and ARIA semantics; missing `aria-live` on async status updates. |
| **Error boundaries & partial-failure isolation** | Single global crash screen (or none) where one failing panel/widget takes down the entire page instead of scoped error boundaries with retry + reporting; `.catch(() => [])` coercing API failures into misleading "No items" empty states. |
| **I18n, RTL & text-resilience** | Hardcoded English strings or sentence concatenation breaking grammar/plurals, fixed pixel widths/heights clipping 40% longer translations, physical `left`/`right` spacing/borders instead of CSS logical properties (`inline-start`/`inline-end`), hardcoded `en-US` date/number/currency formatting. |
| **Design-system & boundary hygiene** | Magic hex colors / arbitrary pixel values bypassing semantic design tokens, giant boolean-prop monolith components instead of composable primitives/slots, raw backend wire DTOs leaked directly into leaf presentational components. |
| **Client observability & RUM** | Swallowed `ErrorBoundary` or `unhandledrejection` failures never sent to error tracking, missing Web Vitals / slow-interaction attribution, or PII/auth inputs captured unmasked in session replays or telemetry breadcrumbs. |

## Surface-to-Lens Assignment Guide

Assign only the lenses that credibly apply to each worker's surface in Phase 1:

- **Routing, Shell & Data Layer:** Race conditions & abort guards, URL as state, server vs. client state, realtime/offline resilience, token/storage hygiene, origin/redirect boundaries, client-only authz handling, memory/subscription leaks.
- **Core Feature Flows & Forms:** Explicit UI state machines, derived vs. effect state, optimistic mutation & form durability, error boundaries & false-empty coercion, INP/main-thread responsiveness.
- **Shared UI Kit / Design System & A11y:** Focus/keyboard/portal architecture, XSS & unsafe sinks, i18n/RTL & text resilience, design-system token & boundary hygiene.
- **Build, SSR / Hydration & Browser Runtime:** Network & render waterfalls, bundle & code-splitting discipline, hydration/CLS/theme stability, CSP/third-party boundaries, client observability & RUM.
- **Desktop / WebView Shell:** Preload/IPC boundary security, protocol/deep-link validation, lifecycle suspend/resume, memory/listener leaks.
