# Repository instructions

- Keep the npm lockfile and Node version in `.node-version`.
- Run `./.codex/verify` for the shared gate and `npm run test:e2e` to test the built site with Playwright and Axe.
- Preserve the exact build checked by Playwright when publishing Pages. See [CI and GitHub Pages](README.md#ci-and-github-pages).
