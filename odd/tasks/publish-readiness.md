# publish-readiness

Public-release cleanup of Ravinto: drop every paid-version reference (the MIT license stays), untrack `.atl/`, upgrade Next.js to 16, and fix the CORS documentation for the home-server deployment.

## Specs

- S1: «quita todo lo que haga referencia a una versión de pago y deja la licencia como MIT.»
- S2: «Aplica el upgrade de Next»
- S3: «sacar el .atl/»
- S4: «Sobre el tema de CORS, el proyecto lo desplegaré en un servidor casero que tengo en mi red domestica, así que lo puedes solucionar también»
- S5: «haz lo que sea para que la aplicación funcione correctamente y sea segura»

## Tasks

- T1 (S1) — remove paid-version references from README.md, DESIGN.md and docker-compose.homelab.yml; inline; commit: 861897f
- T2 (S3) — stop tracking `.atl/`; verified no-op: `git ls-files .atl` is empty and `.atl/.gitignore` contains `*`, so git already ignores it; no commit needed
- T3 (S2) — upgrade Next.js 14 -> 16 with ESLint 9 flat config and a working lint script; inline; commit: 9e63a17
- T4 (S4) — correct the CORS documentation and add the CORS_ORIGINS row to the homelab config table; inline; commit: 8735e22
- T5 (S1, S2, S5) — delete custom foods with the account (fix/delete-account-foods, merged in 655a2d9); commit: 2cbd11b
- T6 (S5) — rate limit by real client IP behind TRUSTED_PROXIES, savepoint fallback for the food delete, pytest suite; commit: ca52022
- T7 (S5) — homelab/dev compose hardening and production CSP tightening; commit: f4389a1
- T8 (S5) — GitHub Actions CI and README refresh; commit: f81502d
- T9 (S5) — right-most untrusted forwarded hop + IP validation + savepoint fallback test + pytest temp cleanup; commit: e7e9032
- T10 (S5) — CI least-privilege permissions, concurrency group and job timeouts; commit: e4f4712
- T11 (S5) — CI builds the Docker images used by docker-compose.homelab.yml after tests pass and publishes them to GHCR on main; commit: pending

Slice boundary: this branch reaches 689 authored changed lines across 9 commits, past the ~400-line review slice; the delivery shape (single PR or chained PRs) is a user decision — candidates are the four work units above plus the earlier publish-readiness slice (861897f, 9e63a17, 8735e22).

## Log

- L1: «quita todo lo que haga referencia a una versión de pago y deja la licencia como MIT. Aplica el upgrade de Next y sacar el .atl/. Sobre el tema de CORS, el proyecto lo desplegaré en un servidor casero que tengo en mi red domestica, así que lo puedes solucionar también»
- L2: «ve con el LICENSE» — licencia elegida: MIT (Sergi Serra, 2026); ya creada antes de esta rama.
- L4: «haz lo que sea para que la aplicación funcione correctamente y sea segura» — hardening pass: T5-T8 above.
- L3: Earlier audit claim that `.atl/` was tracked was wrong: the directory is local tooling hidden by its own `.atl/.gitignore` (`*`). `git ls-files .atl` is empty; no repository change needed for S3.
