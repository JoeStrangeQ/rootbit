# Rootbit website

Astro renders the five public pages. Edit `src/pages`, the shared layout in
`src/components/Site.astro` and the styles in `src`. The published .html URLs
and hash links are kept for existing readers.

From this folder, use Node 22.14 or later in the Node 22 series and Python 3.

```sh
npm ci
npm run build
npm run preview
```

Open http://127.0.0.1:4321. Preview serves the same docs directory as GitHub
Pages, including the compiler, worker scripts, benchmark datasets and WASM.
The build copies only rendered pages, fonts and their licenses. It keeps
CNAME, images and separately built runtime files intact.

Stage website and docs changes before refreshing the repository manifest
from the repository root with `python3 tools/refresh.py`. Include SHA256SUMS
and the rendered pages in the same commit. Use `npm run check` in this
directory to catch stale generated pages.
