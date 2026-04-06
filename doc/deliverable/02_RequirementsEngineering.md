# 1) Stakeholders
| ID     | Stakeholder name            | Description                                                                                      | Role              | Main concerns                                                                                          |
|:-------|:----------------------------|:-------------------------------------------------------------------------------------------------|:------------------|:-------------------------------------------------------------------------------------------------------|
| STK-01 | Registered Citizen          | Any person who creates an account to submit and track urban report issues                        | User              | Quick submission, privacy (anonymous option), transparency (timely feedback on report status)           |
| STK-02 | Unregistered Visitor        | Any person browsing the portal without logging in                                                | User              | Transparency, access to public statistics, easy navigation                                             |
| STK-03 | System Administrator        | IT staff responsible for platform configuration and user management                              | User              | System security, reliability, access to private statistics, maintainability                             |
| STK-04 | Municipal Office            | Office responsible for reviewing incoming reports, accepting/rejecting them, routing to the competent technical office to carry out interventions | User | Workload, easy categorisation, ability to request clarifications from citizens |
| STK-05 | OpenStreetMap Service        | Map service provider                   | External system   | API availability, accuracy, integration reliability, usage policies                |
| STK-06 | Email Service Provider       | Mail service used for verification links and notification emails                                 | External system   | Delivery reliability, latency, service availability                                    |
| STK-07 | Storage Service | External storage for uploaded report images (up to 3 per report)                                 | External system   | Data integrity, performance, storage limits                                                            |
| STK-08 | Cloud Deployment Platform    | Cloud platform hosting the web application                                                       | External system   | Availability, scalability, cost, downtime                                                              |
| STK-09 | Authentication System        | External system managing login and identity/email verification                                   | External system   | Security, reliability, integration complexity                                                          |                                               |
---

# 2) Context Diagram

![Image](/data/img/context-diagram.png)

---

# 3) Interfaces


| ID    | Interface                          | Actor                      | Physical interface                       | Logical interface          |
|:------|:-----------------------------------|:---------------------------|:-----------------------------------------|:---------------------------|
| IF-01 | Citizen Web Interface              | Registered Citizen         | Smartphone/PC with internet connection   | Web UI (responsive)        |
| IF-02 | Public Web Interface               | Unregistered Visitor       | Smartphone/PC with internet connection   | Web UI (responsive)        |
| IF-03 | Operator Dashboard                 | Municipal Office           | PC with internet connection              | Web Dashboard              |
| IF-04 | Admin Dashboard                    | System Administrator       | PC with internet connection              | Web Dashboard (Admin UI)   |
| IF-05 | Map Service Interface              | OpenStreetMap Service      | Internet connection                      | Map API   |
| IF-06 | Email Notification Interface       | Email Service Provider     | Internet connection                      | Email API           |
| IF-07 | Photo Storage Interface            | Storage Service            | Internet connection                 | Storage API          |
| IF-08 | Authentication Interface           | Authentication System      | Internet connection                      | Auth API       |
| IF-09 | Hosting/Deployment Interface       | Cloud Deployment Platform  | Cloud network connection                 | Platform API               |

---

# 4) Personas

| ID     | Name      | Role                  | Background / Context                                                                                                                                                                   | Goals                                                                                                                          | Constraints                                                                                                        | Devices / Usage setting                          | Accessibility / Additional needs                                      |
|:-------|:----------|:----------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------|:----------------------------------------------------------------------|
| PER-01 | Giulia B. | Registered Citizen    | 28-year-old environmentally conscious person who frequently cycles around the city. She often notices urban issues such as potholes or broken streetlights and wants to contribute to improving her environment. | Quickly submit reports while on the move; easily attach photos and tag locations on a map; receive clear updates on resolution. | Limited time to fill out long forms; relies on mobile data, which may be slow  | Smartphone (Android/iOS), mainly outdoors        | High contrast interface and large touch targets                       |
| PER-02 | Matteo V. | Municipal Operator    | 45-year-old municipal operator working in the city maintenance department. He reviews incoming reports, categorises them, assigns them to the appropriate technical teams, and communicates with citizens when clarifications are needed. | Efficiently manage a large number of reports; quickly update report status and assignment; assign reports to the correct technical office; communicate with citizens for clarifications. | High daily workload; must follow municipal procedures and data privacy regulations.                                 | Desktop PC with high-speed office internet connection | Clear dashboard layout, advanced filtering, low eye strain            |
| PER-03 | Luca F.   | System Administrator  | 30-year-old IT professional responsible for maintaining the platform, managing user access, and ensuring system stability and security.                                                  | Monitor system performance and logs; manage user roles and permissions securely; access detailed private statistics.             | Must process complex technical data quickly; zero tolerance for security issues.                                     | Desktop PC with multiple monitors                | Dense dashboards with logs, charts, and system data                   |
| PER-04 | Elena R.  | Unregistered Visitor  | 60-year-old retired teacher who wants to stay informed about issues in her neighbourhood without creating an account. She sometimes shares information with her local community group.    | Browse public reports on an interactive map; filter and sort reports in the table view by category, status, and time period; view public statistics; export report data as CSV to share offline. | Not very tech-savvy; gets easily confused by complex navigation; prefers familiar interaction patterns.              | Tablet or laptop via home Wi-Fi                  | Simple interface, readable fonts, clear icons                         |

---

# 5) User Stories

| ID    | Persona/Role                        | User story (As a… I want… so that…)                                                                                                                                                          |
|:------|:------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| US-01 | Registered Citizen (PER-01)         | As a registered citizen, I want to create an account with email verification so that I can access the platform and submit reports.                                                            |
| US-02 | Registered Citizen (PER-01)         | As a registered citizen, I want to quickly submit a report by pinning a location on the map, adding a title, description, category and up to 3 photos so that the municipality is aware of the issue. |
| US-03 | Registered Citizen (PER-01)         | As a registered citizen, I want to mark my report as anonymous so that my identity is not visible to the public while the municipality can still contact me.                                  |
| US-04 | Registered Citizen (PER-01)         | As a registered citizen, I want to receive in-platform and optional email notifications when my report's status changes so that I stay informed without checking manually.                    |
| US-05 | Registered Citizen (PER-01)         | As a registered citizen, I want to exchange messages with municipal operators through the platform so that I can provide clarifications or receive updates.                                   |
| US-06 | Registered Citizen (PER-01)         | As a registered citizen, I want to view the detail page of any report (title, description, photos, location, status history) so that I can understand the full context of an issue.           |
| US-07 | Municipal Operator (PER-02)         | As a municipal operator, I want to send clarification messages to the reporting citizen so that I can obtain missing information before deciding on a report.                                 |
| US-08 | Municipal Operator (PER-02)         | As a municipal operator, I want to update the status of a report (Assigned, In Progress, Suspended, Rejected, Resolved) so that citizens and colleagues can track progress.                            |
| US-09 | System Administrator (PER-03)       | As a system administrator, I want to manage user accounts and roles so that access control is properly enforced.                                                                              |
| US-10 | System Administrator (PER-03)       | As a system administrator, I want to access private statistics (reports by type, status, reporter, top reporters) so that I can produce management reports and detect anomalies.                 |
| US-11 | System Administrator (PER-03)       | As a system administrator, I want to configure the list of report categories so that the system can adapt to evolving municipal needs.                                                       |
| US-12 | Unregistered Visitor (PER-04)       | As an unregistered visitor, I want to view public statistics so that I can understand overall service performance.                                    |
| US-13 | Unregistered Visitor (PER-04)       | As an unregistered visitor, I want to browse reports on an interactive map so that I can visually explore issues in specific areas of the city.                                               |
| US-14 | Unregistered Visitor (PER-04)       | As an unregistered visitor, I want to filter and sort reports in a table view by category, status, and time period so that I can find relevant issues quickly.                                |
| US-15 | Unregistered Visitor (PER-04)       | As an unregistered visitor, I want to export the filtered report table as CSV so that I can analyse or share the data offline.                                                                |
| US-16 | Registered Citizen (PER-01)         | As a registered citizen, I want to follow reports submitted by other citizens so that I receive notifications about issues I care about even if I did not report them.                        |
| US-17 | Registered Citizen (PER-01)         | As a registered citizen, I want to manage my profile preferences (email notifications on/off, profile picture) so that I can control how I interact with the platform.                       |                                              |

---

# 6) Functional Requirements (FR)

| ID    | Requirement statement (The system shall…)                                                                 | Priority  | User story ID  | Notes |
|:------|:----------------------------------------------------------------------------------------------------------|:----------|:---------------|:------|
| **FR1** | **The system shall provide means to create and manage user accounts**                                   |           |                |       |
| 1.1   | The system shall allow users to register with basic identity information | Critical  | US-01          |       |
| 1.2   | The system shall verify user email through a confirmation link                                            | Critical  | US-01          |       |
| 1.3   | The system shall allow users to log in and log out                                                        | Critical  | US-01          |       |
| 1.4   | The system shall allow users to update profile information   | Important | US-17          |       |
| 1.5   | The system shall allow users to configure notification preferences | Important | US-17          |       |
| **FR2** | **The system shall provide means to create and manage reports**                                          |           |                |       |
| 2.1   | The system shall allow registered users to create reports with title, description, and category            | Critical  | US-02          |       |
| 2.2   | The system shall allow users to select a geographic location on a map                 | Critical  | US-02          |       |
| 2.3   | The system shall allow users to upload up to 3 photos per report                                          | Critical  | US-02          |       |
| 2.4   | The system shall allow users to mark reports as anonymous for public views                                 | Critical | US-03          |       |
| **FR3** | **The system shall provide means to view and search reports**                                            |           |                |       |
| 3.1   | The system shall display reports on an interactive map interface                                           | Critical  | US-13          |       |
| 3.2   | The system shall provide a table view of reports                                                           | Critical  | US-14   |       |
| 3.3   | The system shall allow filtering by category, status, and time period                                     | Critical  | US-14         |       |
| 3.4   | The system shall allow sorting of reports by relevant fields (e.g., date)                                 | Important | US-14          |       |
| 3.5   | The system shall allow exporting filtered report data in CSV format                                       | Important | US-15         |       |
| 3.6   | The system shall provide a report detail page showing title, description, category, location on map, photos, and current status | Critical | US-06 | |
| **FR4** | **The system shall provide report lifecycle management**                                                 |           |                |       |
| 4.1   | The system shall support predefined report statuses (Pending Approval, Assigned, In Progress, Suspended, Rejected, Resolved) | Critical | US-11 |  |
| 4.2   | The system shall allow operators to update report status                                                  | Critical  | US-08          |       |
| **FR5** | **The system shall provide communication features**                                                      |           |                |       |
| 5.1   | The system shall allow messaging between citizens and operators                                           | Critical  | US-05, US-07   |       |
| 5.2   | The system shall notify users when report status changes                             | Critical  | US-04          | By users we mean the report creator and whoever follows the report      |
| 5.3   | The system shall send optional email notifications based on user preferences                              | Important | US-04          |       |
| 5.4   | The system shall allow users to follow reports submitted by others                                        | Important | US-16         |       |
| **FR6** | **The system shall provide administrative functions**                                                    |           |                |       |
| 6.1   | The system shall allow administrators to manage the list of report categories                              | Critical  | US-11         |       |
| 6.2   | The system shall allow administrators to manage user accounts and roles                                   | Critical  | US-09          |       |
| **FR7** | **The system shall provide statistics and analytics**                                                    |           |                |       |
| 7.1   | The system shall provide public statistics  | Important | US-12 | Accessible to all users including unregistered visitors |
| 7.2   | The system shall provide private statistics for administrators  | Important | US-10 |  |

---

# 7) Non-Functional Requirements (NFR)

| ID     | Category        | Requirement statement                                                                                          | Metric / Target                                                        | Verification                                                              | Priority  | Notes |
|:-------|:----------------|:---------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------|:--------------------------------------------------------------------------|:----------|:------|
| NFR-01 | Performance     | The system shall load any page within acceptable time under normal load                                        | Response time ≤ 2 seconds for 95% of requests  | Load testing                           | Critical  |       |
| NFR-02 | Performance     | The system shall render the map view with up to 10,000 report markers without degradation                      | Map interaction (pan, zoom) remains ≤ 300ms                            | Load test with synthetic dataset of 10,000+ geo-located reports           | Critical  |       |
| NFR-03 | Availability    | The system shall be available during standard operating hours with minimal downtime                             | 99.5% uptime measured monthly                                          | Monitoring tools with monthly uptime report           | Critical  |       |
| NFR-04 | Scalability     | The system shall support a growing number of users and reports without architecture changes                     | Up to 50,000 registered users and 200,000 reports                      | Stress testing and capacity planning analysis                             | Important |       |
| NFR-05 | Security        | The system shall protect user credentials with industry-standard hashing                                       | Passwords hashed           | Code inspection and penetration testing                                   | Critical  |       |
| NFR-06 | Security/Safety         | The system shall not expose the identity of citizens who mark a report as anonymous                            | Reporter identity hidden in all public views, API responses, and exports | Manual inspection of public pages, API output             | Critical  |  |
| NFR-07 | Usability       | The system shall allow a registered citizen to submit a complete report with minimal steps                     | Report submission completed in ≤ 5 steps and ≤ 3 minutes              | Usability testing with 10+ representative users (PER-01 profile)          | Critical  |       |
| NFR-08 | Usability       | The system shall provide a responsive interface that adapts to different screen sizes                           | Fully functional on viewports from mobile to desktop  | Cross-device testing on smartphone, tablet, and desktop browsers          | Critical  |       |
| NFR-09 | Efficiency   | The system shall deliver in-platform notifications within acceptable time from a status change                 | Notification visible within 30 seconds of status update                | End-to-end timing test from status change to notification display         | Important |       |
| NFR-10 | Efficiency    | The system shall deliver email notifications within acceptable time from a status change                       | Email sent within 5 minutes of status update                           | End-to-end timing test with email              | Important | |
| NFR-11 | Efficiency         | The system shall enforce photo upload size limits to preserve storage and performance                           | Maximum 5 MB per photo, 3 photos per report                           | Automated upload test with oversized files (expect rejection)             | Important |       |
| NFR-12 | Maintainability         | The codebase must be well-structured and documented for future contributors.                          | Modular architecture, API docs, README     | Code review, documentation audit            | Important |       |
