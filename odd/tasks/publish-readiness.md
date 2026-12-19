# publish-readiness

Public-release cleanup of Ravinto: drop every paid-version reference (the MIT license stays), untrack `.atl/`, upgrade Next.js to 16, and fix the CORS documentation for the home-server deployment.

## Specs

- S1: «quita todo lo que haga referencia a una versión de pago y deja la licencia como MIT.»
- S2: «Aplica el upgrade de Next»
- S3: «sacar el .atl/»
- S4: «Sobre el tema de CORS, el proyecto lo desplegaré en un servidor casero que tengo en mi red domestica, así que lo puedes solucionar también»

## Tasks

- T1 (S1) — remove paid-version references from README.md, DESIGN.md and docker-compose.homelab.yml; inline; commit: 861897f
- T2 (S3) — stop tracking `.atl/`; verified no-op: `git ls-files .atl` is empty and `.atl/.gitignore` contains `*`, so git already ignores it; no commit needed
- T3 (S2) — upgrade Next.js 14 -> 16 with ESLint 9 flat config and a working lint script; inline; commit: 9e63a17
- T4 (S4) — correct the CORS documentation and add the CORS_ORIGINS row to the homelab config table; inline; commit: 8735e22

## Log

- L1: «quita todo lo que haga referencia a una versión de pago y deja la licencia como MIT. Aplica el upgrade de Next y sacar el .atl/. Sobre el tema de CORS, el proyecto lo desplegaré en un servidor casero que tengo en mi red domestica, así que lo puedes solucionar también»
- L2: «ve con el LICENSE» — licencia elegida: MIT (Sergi Serra, 2026); ya creada antes de esta rama.
- L3: Earlier audit claim that `.atl/` was tracked was wrong: the directory is local tooling hidden by its own `.atl/.gitignore` (`*`). `git ls-files .atl` is empty; no repository change needed for S3.
