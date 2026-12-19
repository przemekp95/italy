# Verification evidence

This record covers the Pages release verified on 2026-12-08.

## Local source and tests

- Branch: `feat/milan-net-salary-2026` from `origin/main` `da7b710034e9849b18520b982a046b6690e34834`.
- Domain TDD: RED `e949b13`, GREEN `342e995`.
- UI TDD: RED `0180008`; localized input and combobox regressions also reproduced RED before fixes.
- Fresh local checks before delivery:
  - format, lint and typecheck;
  - 62 unit/component tests;
  - production Vite build;
  - 2 Playwright tests against `dist`, including 320 px keyboard flow and Axe WCAG 2 A/AA + 2.1 AA.

## CI

[GitHub Actions run 48043728545](https://github.com/przemekp95/italy/actions/runs/48043728545) passed its `verify` job on `main` for commit `b98bbb78a268737ff86bea38eaf9a89e46e45c73`.

## Artifact

The same run uploaded [`github-pages` artifact 16160228056](https://api.github.com/repos/przemekp95/italy/actions/artifacts/16160228056) after Playwright and Axe checks ran against `dist`. The deploy job used that artifact directly.

## Deployment

[Deployment 8376037815](https://api.github.com/repos/przemekp95/italy/deployments/8376037815/statuses) succeeded in the `github-pages` environment for commit `b98bbb78a268737ff86bea38eaf9a89e46e45c73`.

## Public runtime

An unauthenticated Chromium smoke test of the [public calculator](https://przemekp95.github.io/italy/) returned HTTP 200 at 1440 px and 320 px. At both widths the page displayed build marker `b98bbb78`, accepted a gross salary of €40,000 using the default 13 payments, showed estimated annual net pay of €27,960.25, and fit the viewport without horizontal scrolling.

## Human acceptance

Automated checks do not prove recruiter/user acceptance. The 10–15 minute walkthrough is prepared, but human acceptance remains a separate external decision.

## Zakres publikacji

Pełna bramka CI pozostaje aktywna. Po udanym poprzednim pushu na main
zmiany wyłącznie w README.md, docs/verification.md lub plikach raportowania
wymienionych w `.github/scripts/delivery.py` pomijają publikację.
Nieznana historia, błąd odczytu poprzedniego przebiegu, zmiana konfiguracji
wdrożenia lub wejścia aplikacji zachowują standardowe wydanie.
Przeniesienie pliku uwzględnia obie ścieżki.
