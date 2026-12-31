# Outcome Commons research interface

React + TypeScript + Vite with Tailwind CSS v4 and genuine shadcn/ui New York v4 Button and Badge components. The native component sources were downloaded from the official free registry at https://ui.shadcn.com/r/styles/new-york-v4/button.json and https://ui.shadcn.com/r/styles/new-york-v4/badge.json on 2026-12-31. Only their `cn` import path was localized to the standard clsx/tailwind-merge helper. Shadcn/ui is MIT licensed; see https://github.com/shadcn-ui/ui/blob/main/LICENSE.md.

```sh
npm ci
npm run build
npm run dev
npm run test:ui
```

The Vite build writes `dist/index.html` and relative assets. The published site should also copy index.html to archive.html; the React route supports both that pathname and #archive. Run `python3 tools/build_research_site.py --sync` from the repository root to copy the verified snapshot into the ignored local public directory, then build and run `python3 tools/build_research_site.py --stage` to install the static site. Both archive paths use the same build, and the fallback archive is generated without JavaScript. All evidence links are relative to the deployed site. No remote fonts or visual assets are fetched. The stage illustration is explicitly not a live transaction.

## Verified UI behavior

The Chromium/Playwright suite passed all three tests: homepage verdict, replay interaction and evidence link, readable primary action, disclosure controls, archive navigation/search; 390px mobile without horizontal overflow, keyboard skip focus and reduced motion; explicit snapshot-fetch failure. Browser screenshot inspection identified and corrected primary CTA contrast. Tests were executed with system Chrome unavailable, using a temporary free `@sparticuz/chromium` package binary via `CHROMIUM_PATH` (not a production dependency), after the official browser CDN was inaccessible in this environment. In a normal CI environment install Playwright's Chromium with `npx playwright install --with-deps chromium` before `npm run test:ui`.
