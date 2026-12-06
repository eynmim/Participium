# Participium

Group 17 · Software Engineering · Politecnico di Torino · A.Y. 2025/2026

Participium is a citizen-participation web system for the Municipality of Turin. Citizens report urban
issues (with a location on the map, a category and up to three photos), municipal operators move each
report through its lifecycle, and everyone can follow progress on a public map and table.

This repository contains the work our team of five students did across the course project: planning,
requirements, modelling, testing and a Docker deployment of the system.

## What we built and what we were given

The course instructors provided the system description, the task specifications (`task/`), the
deliverable templates and the **reference implementation** of the backend and frontend under `src/`.
That application is theirs, not ours. Our team's work is the content of the deliverables listed below:
the documents, the diagrams, the test suites, the Postman collection and the Docker setup.

## Deliverables

| Task | Activity | Where |
|---|---|---|
| 01 | Project management: PBS, WBS, Gantt, critical path, risks | [doc/deliverable/01_ProjectManagement.md](doc/deliverable/01_ProjectManagement.md) |
| 02 | Requirements engineering: stakeholders, context diagram, interfaces, personas, user stories, FR/NFR | [doc/deliverable/02_RequirementsEngineering.md](doc/deliverable/02_RequirementsEngineering.md) |
| 03 | Use case diagram, narratives, traceability | [doc/deliverable/03_UseCases.md](doc/deliverable/03_UseCases.md) |
| 04 | Glossary / class diagram and deployment diagram | [doc/deliverable/04_GlossaryAndDeployment.md](doc/deliverable/04_GlossaryAndDeployment.md) |
| 05 | Black-box testing: equivalence classes, boundaries, pytest suite | [report](doc/deliverable/05_BlackBoxReport.md) · [tests](src/backend/tests/blackbox/) |
| 06 | White-box testing: control-flow graphs, coverage analysis, pytest suite | [report](doc/deliverable/06_WhiteBoxReport.md) · [tests](src/backend/tests/whitebox/) |
| 07 | Coverage-oriented unit, integration and end-to-end tests | [src/backend/tests/](src/backend/tests/) |
| 08 | API acceptance testing with Postman / Newman | [src/backend/postman/](src/backend/postman/) |
| 09 | UI acceptance testing with Selenium | [src/frontend/tests/selenium/](src/frontend/tests/selenium/) |
| 10 | Docker development deployment (Flask, Vite, MySQL 8) | [docker/](docker/) |

## Stack

| Part | Technology |
|---|---|
| Backend | Python, Flask, SQLAlchemy, marshmallow, Swagger/OpenAPI |
| Frontend | React, TypeScript, Vite, Leaflet + OpenStreetMap |
| Database | SQLite by default, MySQL 8 through Docker Compose |
| Testing | pytest, pytest-cov, pytest-mock, Postman/Newman, Selenium |
| Deployment | Docker, Docker Compose |

## Running it

With Docker, from the repository root:

```bash
docker compose -f docker/docker-compose.yml up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:5050/api/v1
- Swagger UI: http://localhost:5050/apidocs/

Seeded demo accounts: `citizen@example.com` / `Citizen123!`, `operator@example.com` / `Operator123!`,
`admin@example.com` / `Admin123!`.

Without Docker, see [src/backend/README.md](src/backend/README.md) and
[src/frontend/README.md](src/frontend/README.md). The backend reads its configuration from environment
variables (`DATABASE_URL`, `SECRET_KEY`, …); the local `.env` file is not included in this repository.

## My contribution (Ali Mansouri)

- Black-box test design and pytest suites for `send_message` and `update_profile`.
- White-box analysis of `NotificationService.notify_status_change`: control-flow graph, coverage
  table and tests.
- Shared integration-test fixtures (`tests/integration/conftest.py`) and integration tests for the
  category repository, storage service and statistics service.
- End-to-end tests for the admin endpoints (users, categories, statistics, role-based access).
- Postman acceptance tests for report creation and public reports.
- Selenium acceptance tests for the operator workflow.

## History

The commit history is the team's real history from the course GitLab, from the first template commit
(March 2026) to the Docker deployment (July 2026). Author emails have been replaced so that no
personal or university addresses are published; course staff commits (template, specifications,
reference code) appear as "Course staff". The instructors' grading report and the local `.env`
file were removed from the history.

## Original course README

The README that came with the course template is kept in [doc/README_course.md](doc/README_course.md).
