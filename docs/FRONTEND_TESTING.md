# Frontend testing

Added after the hackathon on the `feature/post-hackathon-improvements` branch. Before this, the frontend had no automated tests.

No frontend test needs a backend or an API key, and none can reach OpenAI or Anthropic.

## Layers

| Layer | Tool | Where | What it covers |
|---|---|---|---|
| Unit | Jest 27 (bundled with CRA, run via `craco test`) | `src/lib/theme.test.js`, `src/theme-contrast.test.js` | Theme preference logic (Light default, persistence, System following the OS, invalid values); WCAG AA contrast of the colour-token pairs in `theme.css`, both themes |
| Component | Jest + React Testing Library | `src/App.test.js` | Writing Studio as default and first option, studio switching and its ARIA wiring, state kept across switches, the active studio kept across theme changes, workflow guide placement and content (decorative icons hidden), theme radio group. `axios` is mocked and any unexpected call fails the test |
| Browser | Playwright, against the production build | `e2e/*.spec.js` | See the list below |

Browser test coverage:

- **Layout:**
  - header and page at 13 viewports (320×640 to 1920×1080, plus 2560×1440 ultrawide) in both studios;
  - the same workspace width and outer margins in both studios at 1280 to 2560 px, before and after generation, with the Conversation guide aligned to it and the reply kept at a reading width;
  - header order, and the studio switch centred on desktop;
  - 44 px theme and studio touch targets on phones;
  - Conversation Studio inputs aligned and Generate on screen at five laptop and desktop sizes;
  - Writing Studio Generate on screen at 900 px and taller;
  - stacked inputs on phones, and vertical textarea resizing;
  - background coverage of the scrolled page in both themes.
- **Workflow guides:** shown before generation, gone after it without leaving a gap; no entrance animation with reduced motion.
- **Navigation and themes:**
  - Writing Studio as default and first option; a refresh returns to it and stores nothing about the studio;
  - keyboard order matches the visual order;
  - text and the active studio kept across switching, theme changes and resizing;
  - Light default, Dark and Light persistence, System following the OS;
  - visible focus on desktop and phone.
- **Flows:**
  - Conversation Studio: generation, refinement, undo, copy, reset with undo, and errors;
  - Writing Studio: loading, result and missing-key states.

## Local preview with mock responses

```bash
npm run build
npm run preview:mock   # http://127.0.0.1:4180
```

This serves the production build with synthetic `/api` responses. No backend, key or AI service is involved.

- Conversation Studio replies are marked `mock: true`, so they carry the "Demo data" badge.
- Writing Studio output starts with "[Preview mock]".
- Every response is delayed by 0.9 s, so the loading states are visible.

## Running

From `frontend/`:

```bash
npm run test:unit   # unit + component, single run (npm test starts watch mode)
npm run test:e2e    # npm run build, then the Playwright tests
npx playwright test # browser tests only, against the existing build/
```

The browser tests serve `build/` with `e2e/serve-build.js` (Node only, port 4173 or `E2E_PORT`). They use the installed Microsoft Edge by default (`channel: "msedge"`), so no browser download is needed. To use Chrome, set `PLAYWRIGHT_CHANNEL=chrome`. To use Playwright's own Chromium, run `npx playwright install chromium`, then set `PLAYWRIGHT_CHANNEL=` (empty).

## How provider access is prevented

- **Jest:** `axios` is replaced with a mock whose `post` rejects by default.
- **Playwright:** the `page` fixture in `e2e/fixtures.js` routes every request.
  - Requests to the local build and to Google Fonts (needed for realistic text widths) continue.
  - Every other host is aborted.
  - Any `/api/...` call that a test did not mock explicitly is answered with an error and fails the test.
- **Test data:** responses come from `e2e/mocks.js` and are synthetic.

## Dependencies added (dev only)

| Package | Why |
|---|---|
| `@playwright/test` | Real-browser layout measurement at exact viewport widths, `prefers-color-scheme` emulation, and request interception for the mocked API states |
| `@testing-library/react` (v14, the React 18 line) | Rendering components in Jest |
| `@testing-library/jest-dom` | DOM assertions such as `toBeVisible` and `toHaveAttribute` |

`craco.config.js` maps `@/` to `src/` for Jest. It also points two packages at their CommonJS builds, because Jest 27 does not read package `exports` maps: `axios` and `@radix-ui/primitive/is-development`.

## Layout checks

`.app-root` hides horizontal overflow, so the page never scrolls sideways even when something is cut off. `e2e/layout.js` therefore measures the elements themselves:

- header parts that overlap, are clipped, or sit outside the header;
- studio and theme buttons whose labels are clipped;
- any visible element that reaches past the viewport edge, except content inside an element that deliberately scrolls or clips it, such as the writing mode bar.

When run against the build from before the header fix, these checks failed at 320, 768, 1366, 1600 and 1920 px.
