# Product Breakdown Structure (PBS)
![](/data/img/pbs_chart.png)

| ID | Deliverable | Type | Notes |
|:---|:------------|:-----|:------|
| S1 | Account Management Service | Software | Registration and authentication handling |
| S2 | Report Management Service | Software | Core logic for report creation, status handling, and reported locations |
| S3 | Messaging Service | Software | Internal chat between citizens and operators, plus email and in-platform notifications |
| S4 | Administration Service | Software | Tools for operators and municipal offices to manage citizen reports |
| S5 | Statistics Service | Software | Aggregation module for public and private analytics |
| S6 | Web Client | Software | Public portal and citizen/admin UI; responsive web access rather than a native mobile app |
| I1 | Relational DB | Infrastructure | Core database for user profiles, reports, and internal messages |
| I2 | Backup and Disaster Recovery | Infrastructure | Automated backup and recovery for platform data |
| I3 | Storage (Photo Files) | Infrastructure | Storage for photos attached to reports; baseline assumption is up to three photos per report |
| I4 | Web Server | Infrastructure | Configured web server for the application runtime |
| I5 | Cloud Deployment Platform | Infrastructure | Cloud hosting environment for the deployed system |
| I6 | Email Integration | Infrastructure | External SMTP or equivalent service for citizen notifications |
| I7 | OpenStreetMap Integration | Infrastructure | External API connection for map view and geolocation |
| D1 | Requirement Document | Documentation | Functional and non-functional requirements derived from the brief |
| D2 | Architecture and Design Document | Documentation | Database schema, interface design, and overall system architecture |
| D3 | Test Documentation | Documentation | Test plan and validation evidence |
| D4 | User Manual Documentation | Documentation | Guidance for citizens and municipal operators |
| D5 | API Documentation | Documentation | Technical reference for endpoints and external integrations |

The PBS is organized into three deliverable families: software, infrastructure, and documentation. This interpretation matches the baseline scope of Participium as a responsive web application rather than a native mobile product. The decomposition separates directly reviewable outputs from enabling platform components so that both product features and operational dependencies can be accepted explicitly. The main assumptions carried through the plan are that the system is deployed in a cloud environment, relies on external services for maps and email delivery, and supports mobile access through responsive web design rather than a separate mobile app.

---

# Work Breakdown Structure (WBS)
![](/data/img/wbs_diagram.png)

### WBS with traceability to PBS
| ID  | Work package | Traced PBS outputs (IDs) |
|:----|:-------------|:--------------------------|
| 1.1 | Definition of Functional Requirements | D1 |
| 1.2 | Definition of Non-Functional Requirements | D1 |
| 1.3 | User Manual Preparation | D4 |
| 1.4 | API Documentation Preparation | D5 |
| 2.1 | Architecture Definition | D2 |
| 2.2 | Design of Data Storage | D2, I3 |
| 3.1.1 | Implement Account Management | S1 |
| 3.1.2 | Implement Report Management | S2 |
| 3.1.3 | Implement Messaging | S3 |
| 3.1.4 | Implement Administrative Functions | S4 |
| 3.1.5 | Implement Statistics Gathering | S5 |
| 3.2.1 | Public Pages Implementation | S6 |
| 3.2.2 | Citizen Interaction Pages Implementation | S6 |
| 3.2.3 | Admin/Operator Interface Implementation | S6 |
| 3.3.1 | Database Setup and Schema Selection | I1 |
| 3.3.2 | Setup Backup and Recovery | I2 |
| 3.3.3 | Configure Web Server | I4 |
| 3.3.4 | Setup Cloud Deployment Environment | I5 |
| 3.3.5 | Integrate Email Services | I6 |
| 3.3.6 | Setup OpenStreetMap Integration | I7 |
| 3.3.7 | Setup File Handling and Photo Storage | I3 |
| 4.1 | Definition and Execution of the Test Plan | D3 |
| 4.2 | Acceptance Testing with the User | D3, S1, S2, S3, S4, S5, S6 |
| 5.1 | Deployment of the System | S1, S2, S3, S4, S5, S6, I4, I5 |
| 5.2 | Monitoring and Bug-Fixing | S1, S2, S3, S4, S5, S6, I4, I5 |

The WBS is grouped into requirements, architecture/design, implementation, validation, and deployment so that it mirrors the main project phases while still tracing cleanly to the PBS. Within implementation, backend, web client, and infrastructure work are separated because they represent different technical streams with different dependencies and risks. This split assumes the team can work in parallel across analysis, backend, frontend, infrastructure, and documentation, but that requirements and architecture must stabilize before full implementation and system-wide validation.

---

# Gantt, dependencies, and critical path

![](/data/img/gantt_chart.png)

## Activity table
| ID | Activity | Duration | Dependencies | Start | End | Critical | Milestone |
|:---|:---------|:---------|:-------------|:------|:----|:------|:---------|
| T1.1 | Definition of Functional Requirements | 2 weeks | - | Week 1 | Week 2 | Yes | No |
| T1.2 | Definition of Non-Functional Requirements | 2 weeks | - | Week 1 | Week 2 | Yes | No |
| T2.1 | Architecture Definition | 2 weeks | T1.1, T1.2 | Week 3 | Week 4 | Yes | No |
| T2.2 | Design of Data Storage | 2 weeks | T1.1, T1.2 | Week 3 | Week 4 | Yes | No |
| T3.3.4 | Setup the Environment for Cloud Deployment | 1 week | T2.1 | Week 5 | Week 5 | No | No |
| T3.3.3 | Configure Web Server | 1 week | T2.1 | Week 5 | Week 5 | No | No |
| T3.3.1 | Database Setup and Schema Selection | 2 weeks | T2.2 | Week 5 | Week 6 | Yes | No |
| T3.3.7 | Setup File Handling and Photo Storage | 2 weeks | T2.1, T2.2 | Week 5 | Week 6 | Yes | No |
| T3.3.6 | Setup OpenStreetMap Integration | 2 weeks | T2.1 | Week 5 | Week 6 | Yes | No |
| T3.2.1 | Public Pages Implementation | 3 weeks | T2.1 | Week 5 | Week 7 | No | No |
| T3.1.1 | Implement Account Management | 3 weeks | T2.1, T2.2 | Week 5 | Week 7 | Yes | No |
| T3.1.2 | Implement Report Management | 4 weeks | T2.1, T2.2 | Week 5 | Week 8 | Yes | No |
| T3.1.3 | Implement Messaging | 2 weeks | T2.1, T2.2 | Week 7 | Week 8 | No | No |
| T3.3.2 | Setup of Backup and Recovery | 1 week | T3.3.1 | Week 7 | Week 7 | No | No |
| T3.3.5 | Integrate Email Services | 1 week | T2.1, T3.1.1 | Week 8 | Week 8 | No | No |
| T3.1.4 | Implement Administrative Functions | 2 weeks | T2.1, T2.2, T3.1.1, T3.1.2 | Week 9 | Week 10 | No | No |
| T3.1.5 | Implement Statistics Gathering | 2 weeks | T2.1, T2.2, T3.1.1, T3.1.2 | Week 9 | Week 10 | No | No |
| T3.2.2 | Citizen Interaction Pages Implementation | 4 weeks | T2.1, T3.1.1, T3.1.2, T3.3.6, T3.3.7 | Week 9 | Week 12 | Yes | No |
| T3.2.3 | Admin/Operator Interface Implementation | 3 weeks | T2.1, T3.1.1, T3.1.2, T3.1.4 | Week 11 | Week 13 | No | No |
| T1.4 | API Documentation Preparation | 2 weeks | T2.1, T3.1.1, T3.1.2, T3.1.3, T3.1.4, T3.1.5 | Week 11 | Week 12 | No | No |
| T1.3 | User Manual Preparation | 2 weeks | T3.2.1, T3.2.2, T3.2.3 | Week 13 | Week 14 | Yes | No |
| T4.1 | Definition and Execution of the Test Plan | 2 weeks | T3.1.1, T3.1.2, T3.1.3, T3.1.4, T3.1.5, T3.2.1, T3.2.2, T3.2.3, T3.3.1, T3.3.3, T3.3.5, T3.3.6, T3.3.7 | Week 13 | Week 14 | No | No |
| T4.2 | Acceptance Testing with the User | 1 week | T4.1 | Week 15 | Week 15 | Yes | Yes |
| T5.1 | Deployment of the System | 1 week | T4.2, T3.3.3, T3.3.4 | Week 16 | Week 16 | Yes | Yes |
| T5.2 | Monitoring and Bug-Fixing | 1 week | T5.1 | Week 16 | Week 16 | No | No |

## Critical path
`T1.1 → T2.1 → T3.1.2 → T3.2.2 → T1.3 → T4.1 → T4.2 → T5.1`

The schedule uses phased overlap rather than a fully sequential plan. Requirements and architecture are completed first, infrastructure setup starts early, backend and frontend implementation then run in parallel, and documentation and validation are delayed until enough of the system is stable to make them meaningful. The chart marks several activities as critical, but the longest end-to-end chain for delivery is driven mainly by requirements, architecture, report-management implementation, citizen interaction pages, user-facing completion, acceptance, and deployment. External integrations such as email and mapping are scheduled early enough to avoid late-stage surprises, while testing is kept near the end because it depends on integrated functionality across multiple work streams.

---

# Risk Management

**Scales and thresholds**
- **Probability (P)**: 1 (rare) … 5 (almost certain)
- **Impact (I)**: 1 (minor) … 5 (critical)
- **Exposure**: `P × I` (range 1–25)

Risk level thresholds (by exposure):
- **Low**: 1–5
- **Medium**: 6–10
- **High**: 11–16
- **Very High**: >16



## Risks table
| ID | Risk | Category | P | I | P×I | Level | Mitigation / Response strategy |
|:---|:-----|:---------|--:|--:|----:|:------|:-------------------------------|
| R1 | Scalability issues under increasing report volume | Technical | 2 | 4 | 8 | Medium | Plan load testing early and keep service boundaries and queries simple enough to optimize incrementally |
| R2 | Data loss or service interruption due to infrastructure failure | Technical | 2 | 5 | 10 | Medium | Use database backup, restore procedures, and mirrored storage where appropriate |
| R3 | Developer turnover or reduced team availability | Organizational | 2 | 4 | 8 | Medium | Share knowledge across the team, document decisions, and avoid concentrating ownership in one person |
| R4 | Privacy issues caused by exposure of citizen-identifying data | Security/Privacy | 2 | 5 | 10 | Medium | Enforce role-based visibility checks, minimize exposed personal data, and verify privacy rules during testing |
| R5 | Invalid file types or oversized uploads affecting usability or storage | Operational | 3 | 3 | 9 | Medium | Restrict upload types and size, validate on both client and server, and reject unsafe files early |
| R6 | Parallel work creates inconsistent assumptions across backend, frontend, and infrastructure | Organizational | 4 | 3 | 12 | High | Establish shared conventions, keep architecture decisions explicit, and hold regular alignment meetings |
| R7 | Requirements are incomplete or misunderstood | Requirements/Scope | 3 | 4 | 12 | High | Validate requirements early with stakeholders and resolve ambiguities before implementation expands |
| R8 | Email notification delivery fails or behaves inconsistently | External/Third-party | 3 | 4 | 12 | High | Prototype the email integration early, test fallback behavior, and keep in-platform notifications available |
| R9 | Statistics collection or query performance becomes slower than expected | Technical | 3 | 3 | 9 | Medium | Limit analytics scope initially, optimize queries, and add caching only where justified |
| R10 | Photo upload and storage integration causes reliability or cost issues | Technical/Operational | 3 | 3 | 9 | Medium | Validate uploads, cap file size and count, and separate binary storage concerns from relational data |

The most significant risks are the ones that can disrupt coordination or delay delivery on the critical chain, especially requirement errors, parallel-work misalignment, and external-service failures. Their mitigations affect the plan directly: requirements are front-loaded, architecture is defined before large implementation work begins, and third-party integrations are scheduled before final validation so that late surprises are less likely to threaten acceptance and deployment.
