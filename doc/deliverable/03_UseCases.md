# 1) Use Case Diagram

Use cases describe goal-oriented interactions between external actors and the system, showing the main functionalities the system provides to achieve user goals.

![Image](/data/img/use-case-diagram.png)



# 2) Use Case Narratives

## UC1 – Register Account

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC1 – Create Account |
| Scope                   | Participium |
| Level                   | User-Goal |
| Intention in context    | The user wants to create an account |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | Email Service |
| Stakeholders' Interests | Citizens: Secure and simple registration |
| Precondition            | User not registered |
| Minimum guarantees      | Invalid data is rejected |
| Success guarantees      | The account is successfully created |
| Trigger                 | The user clicks on the register button |
| Main success scenario   | 1. The user selects register<br>2. The system shows the registration form<br>3. The user inserts the required data<br>4. The system validates the data<br>5. The user confirms the registration via email<br>6. The system creates the account<br>The use case terminates with success |
| Extensions              | 3a.1 The user cancels the registration<br>3a.2 The system doesn't register the account. Use case fails<br>4a.1 The user inserts invalid input<br>4a.2 The system shows an error and asks for correction<br>4b.1 An account linked to the email already exists<br>4b.2 The system shows an error<br>5a.1 System error during email confirmation<br>5a.2 The use case terminates with failure |

## UC2 – Browse Reports

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC2 – Browse Reports |
| Scope                   | Participium |
| Level                   | User-Goal |
| Intention in context    | A visitor wants to explore existing reports in the system to understand issues reported in the city |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | OpenStreetMap Service |
| Stakeholders' Interests | Visitors: Quick and clear overview of reports<br>Municipality: Transparency of reported issues |
| Precondition            | The system is available and contains reports |
| Minimum guarantees      | The system remains responsive and no data is altered |
| Success guarantees      | Reports are displayed correctly on map and/or list |
| Trigger                 | The user accesses the platform |
| Main success scenario   | 1. The user opens the Participium platform<br>2. The system loads the main interface<br>3. The system retrieves available reports<br>4. The system displays reports on the map or the list<br>5. The user sees the displayed reports<br>The use case terminates with success |
| Extensions              | 2a.1 The system fails to load<br>2a.2 The system displays an error message. Use case fails<br>3a.1 No reports exist<br>3a.2 The system displays an empty state message<br>4a.1 Map service fails<br>4a.2 The system falls back to list/table view |

## UC3 – View Report Details

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC3 |
| Scope                   | Participium |
| Level                   | User-goal |
| Intention in Context    | A user wants to access complete information about a specific report to understand the issue, its location, status, and any updates. |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | OpenStreetMap Service |
| Stakeholders' interests | Citizens: Clearly understand reported issues and their progress<br>Municipality: Present accurate and transparent information |
| Precondition            | At least one report exists in the system |
| Minimum guarantees      | The system displays available report information without exposing invalid or incomplete data |
| Success guarantees      | The user can view full report details including description, location, status, and attachments |
| Trigger                 | User selects a report |
| Main success scenario   | 1. The user accesses the report list or search results<br>2. The user selects a specific report<br>3. The system retrieves the report data<br>4. The system displays report details<br>5. The system displays the report location on the map<br>6. The system displays attached photos<br>7. The system shows additional information<br>8. The user reviews the information<br>The use case terminates with success |
| Extensions              | 3a.1 The report cannot be retrieved (e.g., deleted or unavailable)<br>3a.2 The system displays an error message<br>5a.1 Map data fails to load<br>5a.2 The system displays a placeholder or retry option<br>6a.1 Photos fail to load<br>6a.2 The system displays placeholders or allows retry<br>4a.1 Some report fields are missing<br>4a.2 The system displays available data and hides missing fields |

## UC4 – View Public Statistics

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC4 – View Statistics |
| Scope                   | Participium |
| Level                   | User-Goal |
| Intention in context    | The user wants to view aggregated public statistics about reports to understand trends and overall system activity |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | - |
| Stakeholders' Interests | Citizens: Gain insights into community issues and system effectiveness<br>Municipality: Provide transparency and accountability |
| Precondition            | Statistical data is available in the system |
| Minimum guarantees      | The system displays available statistics even if some data is incomplete |
| Success guarantees      | The user can view clear and meaningful statistics about reports |
| Trigger                 | The user selects the "View Statistics" option |
| Main success scenario   | 1. The user accesses the statistics section<br>2. The system retrieves aggregated report data<br>3. The system processes the data<br>4. The system displays statistics<br>5. The user optionally applies filters<br>6. The system updates the displayed statistics accordingly<br>7. The user reviews the information<br>The use case terminates with success |
| Extensions              | 2a.1 Statistical data cannot be retrieved<br>2a.2 The system displays an error message. Use case fails<br>3a.1 Data processing fails<br>3a.2 The system logs the error and shows partial results if possible<br>4a.1 Visualization fails to load<br>4a.2 The system displays fallback text-based statistics<br>5a.1 The user applies invalid filters<br>5a.2 The system ignores invalid input or requests correction |

## UC5 – Login

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC5 |
| Scope                   | Participium |
| Level                   | User-goal |
| Intention in Context    | The user wants to access their account |
| Primary actor           | Registered Citizen |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: Secure and fast authentication |
| Precondition            | User has a registered account |
| Minimum guarantees      | No unauthorized access |
| Success guarantees      | User is logged in |
| Trigger                 | The user selects the login option |
| Main success scenario   | 1. The user requests login<br>2. The system shows login form<br>3. The user enters credentials<br>4. The system validates credentials<br>5. The system logs the user in<br>The use case terminates with success |
| Extensions              | 3a.1 User cancels<br>3a.2 Use case terminates<br>4a.1 Invalid credentials<br>4a.2 Error shown → go to step 2<br>4b.1 System failure<br>4b.2 Use case terminates with failure |

## UC6 – Logout

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC6 |
| Scope                   | Participium |
| Level                   | User goal |
| Intention in Context    | A user can log out from the system. |
| Primary actor           | Registered Citizen |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: Ability to safely end sessions<br>Municipality: Ensure proper session control for authorized access |
| Precondition            | The user is logged in |
| Minimum guarantees      | - |
| Success guarantees      | User session is terminated securely |
| Trigger                 | User clicks "Logout" |
| Main success scenario   | 1. The user selects the "Logout" option<br>2. The system invalidates the active session<br>3. The system clears session data<br>4. The system redirects the user to the public/home page<br>The use case terminates with success |
| Extensions              | 1a.1 User session already expired<br>1a.2 System redirects to public page<br>2a.1 Session termination fails<br>2a.2 System forces logout and logs the error |

## UC7 – Create Report

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC7 – Create Report |
| Scope                   | Participium |
| Level                   | User-Goal |
| Intention in context    | The user wants to report an issue |
| Primary actor           | Registered Citizen |
| Supporting actors       | OpenStreetMap Service (UC10), Storage Service (UC9) |
| Stakeholders' Interests | Municipality: Receive accurate and useful reports<br>Citizens: Report issues easily and effectively |
| Precondition            | User is logged in |
| Minimum guarantees      | Draft may be saved |
| Success guarantees      | The report is created |
| Trigger                 | The user selects "Create Report" |
| Main success scenario   | 1. The user requests to create a report<br>2. The system shows the report creation form<br>3. The user inserts description and selects category<br>4. The user selects if the report is anonymous<br>5. The user uploads photos (UC9 starts)<br>6. The user selects location on map (UC10 starts)<br>7. The system validates the data<br>8. The system asks for confirmation<br>9. The user confirms<br>10. The system stores the report<br>The use case terminates with success |
| Extensions              | 3a.1 The user cancels report creation<br>3a.2 The system doesn't store the report. Use case fails<br>5a.1 Photo upload fails<br>5a.2 The system shows an error and the use case restarts from step 5<br>6a.1 Location not selected<br>6a.2 The system shows an error and the use case restarts from step 6<br>7a.1 Invalid or incomplete data<br>7a.2 The system shows an error and asks for correction<br>9a.1 The user does not confirm<br>9a.2 The system doesn't store the report. Use case fails<br>10a.1 System/database error<br>10a.2 The system saves a draft and the use case terminates with failure |

## UC8 – Update Profile

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC8 |
| Scope                   | Participium |
| Level                   | User-goal |
| Intention in Context    | A registered user wants to modify their personal information (e.g. name, preferences)  |
| Primary actor           | Registered Citizen |
| Supporting actors       | - |
| Stakeholders' interests | Municipality: ensure reliable user data for communication and system use<br>Citizens: maintain accurate personal information and preferences |
| Precondition            | The user is authenticated and has an active session |
| Minimum guarantees      | Invalid or incomplete updates do not overwrite existing valid data |
| Success guarantees      | The user's profile is successfully updated and stored in the system |
| Trigger                 | The user selects the "Edit/Update Profile" option |
| Main success scenario   | 1. The user navigates to the profile section<br>2. The system displays current profile information<br>3. The user selects fields to update<br>4. The user edits the desired information<br>5. The user submits the updated profile<br>6. The system validates the input data<br>7. The system updates the profile in the database<br>8. The system confirms the update to the user<br>The use case terminates with success |
| Extensions              | 1a.1 User session expired<br>1a.2 The system redirects to login page<br>4a.1 The user enters invalid or incomplete data<br>4a.2 The system highlights errors and requests correction<br>6a.1 Validation fails (e.g., invalid format, duplicate data)<br>6a.2 The system rejects the update and displays an error<br>7a.1 System/database error occurs<br>7a.2 The system informs the user and retains previous data |

## UC9 – Upload Photos

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC9 |
| Scope                   | Participium |
| Level                   | User goal |
| Intention in Context    | A user wants to attach one or more photos to a report to provide visual evidence of an issue. |
| Primary actor           | Registered Citizen |
| Supporting actors       | Storage Service |
| Stakeholders' interests | Citizens: Provide clear visual proof to support their reports<br>Municipality: Better understand and validate reported issues |
| Precondition            | User is creating a report |
| Minimum guarantees      | No invalid files are stored |
| Success guarantees      | Photos are uploaded and linked to the report |
| Trigger                 | User selects the option to upload a photo |
| Main success scenario   | 1. The user opens the report creation interface<br>2. The user selects the "Upload Photo" button<br>3. The system prompts the user to choose a file or take a photo<br>4. The user selects or captures a photo<br>5. The system validates the file<br>6. The system uploads the photo to the storage service<br>7. The system displays a preview of the uploaded photo<br>8. The user confirms<br>The use case terminates with success |
| Extensions              | 4a.1 The user cancels photo selection<br>4a.2 The system returns to the previous step<br>5a.1 File format is not supported<br>5a.2 The system shows an error and requests a valid file<br>5b.1 File size exceeds limit<br>5b.2 The system rejects the upload and informs the user<br>6a.1 Upload fails (e.g., network issue)<br>6a.2 The system allows retry<br>8a.1 Photo preview fails to load<br>8a.2 The system displays a placeholder and allows re-upload |

## UC10 – Select Location on Map

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC10 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to accurately specify the location of an issue by selecting a point on the map when creating or editing a report. |
| Primary actor           | Registered Citizen |
| Supporting actors       | OpenStreetMap Service |
| Stakeholders' interests | Municipality: Receive accurate location data to act efficiently<br>Citizen: easily and precisely indicate where the issue is located |
| Precondition            | The user is creating or editing a report and the map interface is available |
| Minimum guarantees      | The system does not store incorrect or incomplete location data |
| Success guarantees      | Location is correctly saved and associated with the report |
| Trigger                 | The user opens the map interface to select a location |
| Main success scenario   | 1. The user opens the report creation/edit page<br>2. The system displays the interactive map<br>3. The system loads map data from the OpenStreetMap service<br>4. The user navigates the map<br>5. The user selects a location<br>6. The system captures the geographic coordinates<br>7. The system displays a marker at the selected location<br>8. The user confirms the selected location<br>9. The system stores the location as part of the report<br>The use case terminates with success |
| Extensions              | 3a.1 Map service fails to load<br>3a.2 The system displays an error and allows retry<br>5a.1 The user selects an invalid area (e.g., outside supported region)<br>5a.2 The system shows a warning and prevents confirmation<br>6a.1 Coordinates cannot be retrieved<br>6a.2 The system asks the user to reselect the location<br>8a.1 The user cancels the selection<br>8a.2 The system returns to the previous step without saving |

## UC11 – Filter/Search Reports

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC11 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to quickly find relevant reports by applying search criteria or filters instead of browsing all available reports. |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: efficiently find relevant reports<br>Municipality: improve visibility and accessibility of reported issues |
| Precondition            | Reports exist in the system |
| Minimum guarantees      | - |
| Success guarantees      | The user receives a filtered list of reports matching the selected criteria |
| Trigger                 | The user accesses the report list and uses search or filter options |
| Main success scenario   | 1. The user opens the report listing page<br>2. The system displays all available reports<br>3. The user enters a keyword and selects filters<br>4. The user applies the search/filter<br>5. The system processes the query<br>6. The system retrieves matching reports<br>7. The system displays the filtered list of reports<br>The use case terminates with success |
| Extensions              | 2a.1 No reports exist in the system<br>2a.2 The system displays an empty list<br>3a.1 The user provides invalid or empty input<br>3a.2 The system ignores invalid filters or prompts correction<br>6a.1 No reports match the criteria<br>6a.2 The system displays an empty result message<br>5a.1 The search process fails<br>5a.2 The system displays an error and suggests retry |


## UC12 – Follow Report

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC12 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to follow a report to receive updates about its progress without actively checking it. |
| Primary actor           | Registered Citizen |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: receive updates<br>Municipality: keep users informed |
| Precondition            | User is authenticated, the report exists |
| Minimum guarantees      | No duplicate follow subscriptions are created |
| Success guarantees      | The report is added to the user's followed list and linked to notifications |
| Trigger                 | User clicks "Follow" |
| Main success scenario   | 1. The user opens a report<br>2. The system displays report details<br>3. The user selects the "Follow" option<br>4. The system checks if the user is already following the report<br>5. The system registers the follow action<br>6. The system confirms the action<br>7. The system links the report to the user's notification preferences<br>The use case terminates with success |
| Extensions              | 1a.1 The report does not exist or cannot be loaded<br>1a.2 The system shows an error message<br>4a.1 The user is already following the report<br>4a.2 The system informs the user and prevents duplication<br>5a.1 The follow action fails (e.g., system error)<br>5a.2 The system displays an error message and suggests retry |

## UC13 – Export as CSV

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC13 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to export a set of reports (optionally filtered) into a CSV file for offline analysis, sharing, or reporting purposes. |
| Primary actor           | Unregistered Visitor |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: download and analyse report data externally<br>Municipality: enable transparency and data reuse |
| Precondition            | Reports exist in the system and the user has access to the report list (filtered or unfiltered) |
| Minimum guarantees      | The system generates a valid CSV file even if the dataset is empty |
| Success guarantees      | The user successfully downloads a CSV file containing the selected report data |
| Trigger                 | The user selects the "Export as CSV" option from the report list or after applying filter |
| Main success scenario   | 1. The user accesses the report list or filtered results<br>2. The user selects "Export as CSV" option<br>3. The system retrieves the current dataset<br>4. The system formats the data into CSV structure<br>5. The system generates the CSV file<br>6. The system prompts the user to download the file<br>7. The user downloads the CSV file<br>The use case terminates with success |
| Extensions              | 3a.1 No reports match the current filters<br>3a.2 The system generates an empty CSV file with headers only<br>4a.1 Data formatting fails<br>4a.2 The system logs the error and informs the user<br>5a.1 File generation fails<br>5a.2 The system displays an error and allows retry<br>6a.1 Download fails (e.g., network/browser issue)<br>6a.2 The system allows the user to retry the download |


## UC14 – Receive Notifications

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC14 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to receive notifications about updates related to reports they created or follow, in order to stay informed about progress and outcomes. |
| Primary actor           | Registered Citizen |
| Supporting actors       | Email Service |
| Stakeholders' interests | Citizens: stay informed about report updates without checking manually<br>Municipality: ensure transparency and user engagement |
| Precondition            | The user is registered, has enabled notifications, and is following a post |
| Minimum guarantees      | No incorrect or duplicate notifications are displayed |
| Success guarantees      | The user receives and can view relevant notifications |
| Trigger                 | A relevant system event occurs (e.g., report status update, new message) |
| Main success scenario   | 1. A relevant event occurs<br>2. The system detects that the event concerns the user<br>3. The system generates a notification<br>4. The system sends the notification<br>5. The system stores the notification in the user's notification list<br>6. The user accesses the notification panel<br>7. The system displays the list of notifications<br>8. The user selects a notification<br>9. The system redirects the user to the related content<br>The use case terminates with success |
| Extensions              | 4a.1 Notification delivery fails<br>4a.2 The system logs the error and retries if possible<br>4b.1 Email service is unavailable<br>4b.2 The system delivers only in-app notification<br>6a.1 The user has no notifications<br>6a.2 The system displays an empty notification view<br>8a.1 The referenced content is no longer available<br>8a.2 The system displays an error message |

## UC15 – Send/Receive Messages

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC15 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | A user wants to communicate directly with municipal operators regarding a report to clarify details or request updates. |
| Primary actor           | Registered Citizen |
| Supporting actors       | - |
| Stakeholders' interests | Citizens: ask questions and receive clarifications about their reports<br>Municipality: Improve coordination and reduce misunderstandings |
| Precondition            | User is logged in and a report exists |
| Minimum guarantees      | Messages are not lost and no invalid message is stored |
| Success guarantees      | Messages are successfully sent, stored, and displayed to recipients |
| Trigger                 | The user opens a report and selects the messaging option |
| Main success scenario   | 1. The user opens a specific report<br>2. The system displays the message interface<br>3. The user types a message<br>4. The user confirms to send the message<br>5. The system validates the message content<br>6. The system stores the message<br>7. The system delivers the message to the recipient<br>8. The recipient views the message in the platform<br>The use case terminates with success |
| Extensions              | 3a.1 The user cancels message composition<br>3a.2 The use case terminates with failure<br>5a.1 The message is empty or invalid<br>5a.2 The system shows an error and asks for correction<br>6a.1 System/database error<br>6a.2 The system does not save the message and the use case terminates with failure<br>7a.1 Message delivery fails<br>7a.2 The system retries delivery or shows an error message |

## UC16 – Update Report Status

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC16 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | The municipal operator wants to update the status of a report |
| Primary actor           | Municipal Operator |
| Supporting actors       | - |
| Stakeholders' interests | Municipality: track report progress efficiently<br>Citizens: be informed about the status of their reports |
| Precondition            | Report exists and is accessible |
| Minimum guarantees      | No invalid status is stored |
| Success guarantees      | The report status is successfully updated |
| Trigger                 | The municipal operator selects to update the report status |
| Main success scenario   | 1. The operator selects a report<br>2. The system shows current report details and status options<br>3. The operator selects a new status (e.g., open, in progress, closed)<br>4. The system validates the selected status<br>5. The system updates the report status<br>6. The system confirms the update<br>The use case terminates with success |
| Extensions              | 1a.1 The report does not exist<br>1a.2 The system shows an error and the use case terminates with failure<br>3a.1 The operator cancels the operation<br>3a.2 The use case terminates with failure<br>4a.1 Invalid status selected<br>4a.2 The system shows an error and asks for correction<br>5a.1 System/database error<br>5a.2 The system does not update the status and the use case terminates with failure |

## UC17 – Manage Users

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC17 |
| Scope                   | Participium |
| Level                   | User Goal |
| Intention in Context    | The administrator wants to manage user accounts |
| Primary actor           | Administrator |
| Supporting actors       | - |
| Stakeholders' interests | Municipality: ensure proper system usage |
| Precondition            | Administrator is logged into the system |
| Minimum guarantees      | No invalid changes are stored |
| Success guarantees      | User data is correctly modified |
| Trigger                 | The administrator selects "Manage Users" |
| Main success scenario   | 1. The administrator requests the list of users<br>2. The system displays all users<br>3. The administrator selects a user<br>4. The administrator modifies or deletes the user<br>5. The system validates the changes<br>6. The system saves the changes<br>7. The system confirms the operation<br>The use case terminates with success |
| Extensions              | 1a.1 No users available<br>1a.2 The system shows an empty list<br>3a.1 The selected user does not exist<br>3a.2 The system shows an error<br>4a.1 The administrator cancels the operation<br>4a.2 The use case terminates with failure<br>5a.1 Invalid data entered<br>5a.2 The system shows an error and asks for correction<br>6a.1 System/database error<br>6a.2 The changes are not saved and the use case terminates with failure |

## UC18 – Manage Categories

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC18 |
| Scope                   | Participium |
| Level                   | User-Goal |
| Intention in Context    | The admin wants to manage report categories in order to ensure reports are properly classified and organized. |
| Primary actor           | Administrator |
| Supporting actors       | - |
| Stakeholders' interests | Admin: Maintain a clear and structured category system<br>Citizens: Easily select appropriate categories when reporting issues<br>Municipality: Improve report processing and classification |
| Precondition            | The admin is logged into the system |
| Minimum guarantees      | The system maintains consistency of existing categories and prevents invalid operations |
| Success guarantees      | Categories are successfully created, updated, or deleted |
| Trigger                 | The admin accesses the category management interface |
| Main success scenario   | 1. The admin navigates to the category management section<br>2. The system displays the list of existing categories<br>3. The admin selects an action (create, edit, or delete)<br>4. The admin enters or modifies category information<br>5. The system validates the input data<br>6. The system saves the changes<br>7. The system updates and displays category list<br>The use case terminates with success |
| Extensions              | 3a.1 The admin chooses to create a new category<br>3a.2 The system displays an empty input form<br>3b.1 The admin chooses to edit a category<br>3b.2 The system displays the selected category data<br>3c.1 The admin chooses to delete a category<br>3c.2 The system displays the selected category data<br>3c.3 The admin confirms deletion<br>3c.4 The system removes the category<br>5a.1 The admin enters invalid or empty data<br>5a.2 The system displays an error and requests correction<br>6a.1 The system fails to save changes<br>6a.2 The system shows an error and no changes are applied |

## UC19 – View Private Statistics

| Use Case                |                             |
|:------------------------|:----------------------------|
| ID                      | UC19 |
| Scope                   | Participium |
| Level                   | User-goal |
| Intention in Context    | The admin wants to view system statistics to monitor platform usage and performance of report handling. |
| Primary actor           | Administrator |
| Supporting actors       | - |
| Stakeholders' interests | Admin: access clear and useful analytics<br>Municipality: monitor efficiency and responsiveness to reports |
| Precondition            | The admin is logged into the system and statistical data exists |
| Minimum guarantees      | The system does not modify any data while displaying statistics |
| Success guarantees      | Relevant statistics are displayed accurately |
| Trigger                 | The admin accesses the statistics/dashboard section |
| Main success scenario   | 1. The admin navigates to the statistics dashboard<br>2. The system retrieves statistical data<br>3. The system processes and aggregates the data<br>4. The system displays statistics using charts and summaries<br>5. The admin reviews the displayed information<br>The use case terminates with success |
| Extensions              | 2a.1 No statistical data is available<br>2a.2 The system displays an empty state message<br>2b.1 Data retrieval fails<br>2b.2 The system displays an error message<br>4a.1 Visualization component fails<br>4a.2 The system displays statistics in a simplified textual format |

# 3) Traceability Table

The traceability table establishes a clear mapping between system requirements and use cases, ensuring that each requirement is properly addressed by one or more use cases and enabling verification, consistency, and completeness of the system specification.

| UC ID | REQ ID |
| :---- | :----- |
| UC1   | FR-1.1 |
| UC1   | FR-1.2 |
| UC5   | FR-1.3 |
| UC6   | FR-1.3 |
| UC8   | FR-1.4 |
| UC8   | FR-1.5 |
| UC7   | FR-2.1 |
| UC10  | FR-2.2 |
| UC9   | FR-2.3 |
| UC7   | FR-2.4 |
| UC2   | FR-3.1 |
| UC2   | FR-3.2 |
| UC11  | FR-3.3 |
| UC11  | FR-3.4 |
| UC13  | FR-3.5 |
| UC3   | FR-3.6 |
| UC16  | FR-4.1 |
| UC16  | FR-4.2 |
| UC15  | FR-5.1 |
| UC14  | FR-5.2 |
| UC14  | FR-5.3 |
| UC12  | FR-5.4 |
| UC18  | FR-6.1 |
| UC17  | FR-6.2 |
| UC4   | FR-7.1 |
| UC19  | FR-7.2 |
