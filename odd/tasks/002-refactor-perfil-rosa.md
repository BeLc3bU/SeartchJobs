# Refactorización del Perfil de Empleo: Transición a Perfil Remoto de Rosa

## Objective and problem
Refactorizar el motor de búsqueda, matching, conectores, pruebas y plantillas de AlertasEmpleo para orientar el sistema al perfil de Rosa:
- 100% Teletrabajo / trabajo desde casa en España.
- Formación reglada: Bachillerato.
- Horario: Tiempo parcial por la tarde (media jornada / vespertino) o fines de semana.
- Áreas de interés: Atención al cliente (chat/ticketing/email), Grabación de datos (Data Entry), Auxiliar administrativa / Gestión documental básica, Ecommerce / Marketplaces (atención postventa y pedidos) y Moderación de contenidos.
- Filtros de descarte estrictos: Exclusión de jornada completa, turnos de mañana, trabajo presencial, ventas comerciales / llamadas frías / comisiones, contratos autónomos/mercantiles, requisitos de titulación universitaria y ofertas en otros idiomas.

## Scope and constraints
- Rama: main
- Runner de tests: `python -m unittest tests/test_agent.py`
- Formato ODD: TDD determinista (RED -> GREEN -> REFACTOR)
- Respeto a arquitectura modular (`src/matching/`, `src/connectors/`, `src/notifiers/`, `src/core/`)

## Specs
- **S1 (Perfil y Keywords de Rosa):** Definir en `src/matching/profile.py` las keywords de atención al cliente, data entry, auxiliar administrativo, ecommerce y moderación de contenidos; palabras clave excluidas (ventas, comisiones, llamadas frías, autónomos); titulaciones admitidas (Bachillerato, ESO, FP medio/superior) y titulaciones excluidas (universitarias obligatorias).
- **S2 (Motor de Matching Refactorizado):** Adaptar `src/matching/matcher.py` para exigir 100% remoto / desde casa, compatibilidad con Bachillerato, tiempo parcial de tarde y afinidad con las áreas de Rosa, clasificando en A (encaje directo), B (validar horario o inglés) o C (descarte estricto).
- **S3 (Conectores Adaptados a Remoto y Áreas de Rosa):** Reconfigurar los conectores en `src/connectors/` (InfoJobs, Indeed, LinkedIn, JobToday, Tecnoempleo) para buscar empleos de teletrabajo a tiempo parcial / tardes en soporte, administración, data entry y ecommerce.
- **S4 (Actualización de Asistente de Postulación):** Actualizar los documentos de `.agents/skills/job-application-assistant/` (`01-candidate-profile.md`, `02-behavioral-profile.md`, `04-job-evaluation.md`, `05-cv-templates.md`, `06-cover-letter-templates.md`, `07-interview-prep.md`, `SKILL.md`) con la información de Rosa.
- **S5 (Suite de Pruebas Unitarias TDD):** Adaptar y expandir `tests/test_agent.py` reflejando los nuevos casos de prueba de Rosa (soporte, data entry, administración, descarte de ventas/comisiones/autónomos/presencial/mañanas).

## Tasks
- [x] T1 (S5): Adaptar suite de pruebas `tests/test_agent.py` a los criterios de Rosa (fase RED: 10 fallos esperados). | Ruta: tests/test_agent.py
- [x] T2 (S1, S2): Implementar nuevo `src/matching/profile.py` y `src/matching/matcher.py` con filtros para Rosa (fase GREEN). | Rutas: src/matching/profile.py, src/matching/matcher.py
- [x] T3 (S3): Reconfigurar URLs y consultas en los conectores de `src/connectors/` (InfoJobs, Indeed, LinkedIn, JobToday). | Rutas: src/connectors/
- [x] T4 (S4): Actualizar perfiles, estilo y pautas en `.agents/skills/job-application-assistant/`, `AGENTS.md`, `src/core/agent.py` y `src/bot_listener.py`. | Rutas: .agents/skills/job-application-assistant/, AGENTS.md, src/core/agent.py, src/bot_listener.py
- [x] T5 (S5): Ejecutar verificación completa con `python -m unittest tests/test_agent.py` (27 de 27 tests superados). | Ruta: tests/test_agent.py
- [x] T6 (S4, S5): Actualizar textos de Rosa en `cloudflare-worker/worker.js`, adaptar `tests/test_matcher.py`, sincronizar con `origin/main` (`6ffe86d`) y verificar suite completa (`pytest tests/ -v`: 42/42 passed). | Rutas: cloudflare-worker/worker.js, tests/test_matcher.py

## Log
- L1 (2026-11-16): Petición del usuario para refactorizar el sistema de alertas de empleo para su mujer Rosa (Bachillerato, teletrabajo, parcial tardes, soporte/admin/data entry/ecommerce/moderación, sin ventas ni autónomo).
- L2 (2026-11-16): Creación de especificación ODD y pruebas unitarias de Rosa en `tests/test_agent.py` provocando fase RED controlada.
- L3 (2026-11-16): Actualización de diccionarios en `src/matching/profile.py` y lógica de evaluación en `src/matching/matcher.py`, alcanzando fase GREEN.
- L4 (2026-11-16): Adaptación de conectores a búsquedas remotas de atención al cliente, administración y data entry.
- L5 (2026-11-16): Actualización completa de la suite de habilidades de postulación de Rosa y paso limpio de los 27 tests unitarios.
- L6 (2026-12-23): Actualización de `cloudflare-worker/worker.js` y `tests/test_matcher.py`, fast-forward con `origin/main` (`6ffe86d`) y validación completa (27/27 unittest, 42/42 pytest). Listo para `git push` del usuario.
