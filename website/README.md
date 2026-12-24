# Rootbit website

Astro renders the six pages. Edit `src/pages`, the shared layout in
`src/components/Site.astro` and the styles in `src`. The canonical routes use directory indexes. The old HTML pages redirect with the query string and fragment intact.

Use Python 3 and Node 22.23.2. From this folder, run `nvm use` to select the pinned Node version.

```sh
npm ci
npm run build
npm run preview
```

Open http://127.0.0.1:4321. Preview serves the same docs directory as GitHub
Pages, including the compiler, worker scripts, benchmark datasets and WASM.
The build copies only rendered pages, redirects, fonts and their licenses. It keeps
CNAME, images and separately built runtime files intact.

Stage website and docs changes before refreshing the repository manifest
from the repository root with `python3 tools/refresh.py`. Include SHA256SUMS
and the rendered pages in the same commit. Use `npm run check` in this
directory to catch stale generated pages.

## Rootbit Flow

The six Astro routes use the navigation, search, social metadata and section
links in `src/components/Site.astro`. The home tour lives in
`src/pages/index.astro`. The eleven standalone routes are maintained directly
in `docs`. Keep the shared files in `docs/flow.css`, `docs/flow.js` and
`docs/flow.svg` accessible to both sets of routes. The landing page also
loads `docs/flow-home.css` and `docs/flow-home.js`.

The fee tour uses saved v4.0.0 source, IR, assembly and outcomes for 25,
10,000 and 10,001 basis points. It does not compile the example on page load.
The particle views are illustrations. To compile interactively, open a playground.

Both workers load the interpreter from `docs/playground/wasm/`. Each still
loads its own compiler archive. Keep the runtime version and licenses together
when updating Pyodide. The build runs `check-flow.mjs` to catch missing
illustrations, scripts, styles and runtime files. Test both editors with
external requests blocked, then check mobile menus, reduced motion, and the
three stages of the fee tour in both scrolling directions.

For browser regression tests, pass a fresh Playwright page and the local
origin (without a trailing slash) to the function exported by
`check-interactions.cjs`. It checks keyboard access on all six Astro routes,
desktop navigation after resizing, the fee input branch and the rejected case.
