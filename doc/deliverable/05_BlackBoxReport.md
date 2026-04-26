## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py` 

Prototype: `authenticate(identifier: str, password: str) -> User`

| TC-ID | identifier | password | Expected | Fixture |
| :---- | :--------- | :------- | :------- | :------ |
|AUTH-01|"mario.rossi"|"CorrectPassword123"|returns User| existing verified user|
|AUTH-02|""|"password123"| raises ValidationError|none|
|AUTH-03|"mario.rossi|""| raises ValidationError| none|
|AUTH-04|"unknown_user"|"password123"|raises ValidationError|user does not exist|
|AUTH-05|"mario.rossi"|"WrongPassword"|raises ValidationError|wrong password|

## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
|  |  |  |  |

## 3 `participium.core.status_flow.ensure_transition_allowed`

Suggested test file: `test_status_flow.py`

Prototype: `ensure_transition_allowed(current_status: ReportStatus, next_status: ReportStatus) -> bool`

Allowed transitions:
`Pending Approval -> Pending Approval | Assigned | Rejected`;
`Assigned -> Assigned | In Progress | Suspended | Resolved`;
`In Progress -> In Progress | Suspended | Resolved`;
`Suspended -> Suspended | In Progress | Resolved`;
`Rejected -> Rejected`;
`Resolved -> Resolved`.

| TC-ID | current_status | next_status | Expected | Fixture |
| :---- | :------------- | :---------- | :------- | :------ |
| SF-1.1 | PENDING_APPROVAL   | PENDING_APPROVAL  | True               | —       |
| SF-1.2 | PENDING_APPROVAL   | ASSIGNED          | True               | —       |
| SF-1.3 | PENDING_APPROVAL   | REJECTED          | True               | —       |
| SF-1.4 | ASSIGNED           | ASSIGNED          | True               | —       |
| SF-1.5 | ASSIGNED           | IN_PROGRESS       | True               | —       |
| SF-1.6 | ASSIGNED           | SUSPENDED         | True               | —       |
| SF-1.7 | ASSIGNED           | RESOLVED          | True               | —       |
| SF-1.8 | IN_PROGRESS        | IN_PROGRESS       | True               | —       |
| SF-1.9 | IN_PROGRESS        | SUSPENDED         | True               | —       |
| SF-1.10 | IN_PROGRESS        | RESOLVED          | True               | —       |
| SF-1.11 | SUSPENDED          | SUSPENDED         | True               | —       |
| SF-1.12 | SUSPENDED          | IN_PROGRESS       | True               | —       |
| SF-1.13 | SUSPENDED          | RESOLVED          | True               | —       |
| SF-1.14 | REJECTED           | REJECTED          | True               | —       |
| SF-1.15 | RESOLVED           | RESOLVED          | True               | —       |
| SF-2.1 | PENDING_APPROVAL   | RESOLVED          | ValidationError    | —       |
| SF-2.2 | ASSIGNED           | PENDING_APPROVAL  | ValidationError    | —       |
| SF-2.3 | IN_PROGRESS        | REJECTED          | ValidationError    | —       |
| SF-2.4 | SUSPENDED          | ASSIGNED          | ValidationError    | —       |
| SF-2.5 | REJECTED           | IN_PROGRESS       | ValidationError    | —       |
| SF-2.6 | RESOLVED           | SUSPENDED         | ValidationError    | —       |


## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

| TC-ID | reporter | category_id | title | description | latitude | longitude | photos | is_anonymous | Expected | Fixture |
| :---- | :------- | :---------- | :---- | :---------- | :------- | :-------- | :----- | :----------- | :------- | :------ |
|  |  |  |  |  |  |  |  |  |  |  |

## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype: `update_status(report_id: int, operator: User, next_status_value: str, note: str | None = None) -> Report`

| TC-ID | report_id | operator | next_status_value | note | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :------ |
|  |  |  |  |  |  |  |

## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`

| TC-ID | category_id | status | date_from | date_to | sort | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ |
| TC-01 | — | — | — | — | — | Returns all 3 public reports as `list[Report]` | `seed_list_public_reports_data` |
| TC-02 | `CATEGORY_ID_SEWERAGE` | — | — | — | — | Returns the 2 sewerage reports only | `seed_list_public_reports_data` |
| TC-03 | `UNKNOWN_CATEGORY_ID` | — | — | — | — | Returns `[]` | `seed_list_public_reports_data` |
| TC-04 | — | `RESOLVED` | — | — | — | Returns the 2 resolved reports only | `seed_list_public_reports_data` |
| TC-05 | — | `REJECTED` | — | — | — | Returns `[]` (no reports have that status) | `seed_list_public_reports_data` |
| TC-06 | — | — | `TIMESTAMP_MID` | — | — | Returns 2 reports; all have `created_at >= TIMESTAMP_MID` | `seed_list_public_reports_data` |
| TC-07 | — | — | — | `TIMESTAMP_MID` | — | Returns 2 reports; all have `created_at <= TIMESTAMP_MID` | `seed_list_public_reports_data` |
| TC-08 | — | — | `TIMESTAMP_MID` | `TIMESTAMP_MID` | — | Returns exactly 1 report with `created_at == TIMESTAMP_MID` | `seed_list_public_reports_data` |
| TC-09 | — | — | `TIMESTAMP_NEW` | `TIMESTAMP_OLD` | — | Returns `[]` (inverted range, no report can satisfy both bounds) | `seed_list_public_reports_data` |
| TC-10 | — | — | — | — | `"asc"` | Reports ordered oldest → newest | `seed_list_public_reports_data` |
| TC-11 | — | — | — | — | `"desc"` | Reports ordered newest → oldest | `seed_list_public_reports_data` |
| TC-12 | — | — | — | — | *(default)* | Same order as explicit `"desc"` | `seed_list_public_reports_data` |
| TC-13 | `CATEGORY_ID_SEWERAGE` | `RESOLVED` | `TIMESTAMP_MID` | `TIMESTAMP_NEW` | `"asc"` | Returns exactly 1 report satisfying all constraints, ordered asc | `seed_list_public_reports_data` |


## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

| TC-ID | report | sender | body | Expected | Fixture |
| :---- | :----- | :----- | :--- | :------- | :------ |
| SM-1 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `"Need more details about the location."` | `Message` with `sender_id=OPERATOR.id`, `recipient_id=REPORTER.id` | `seed_send_message_data` |
| SM-2 | `REPORT_WITH_PRIOR_MESSAGE` | `REPORTER` | `"Thanks for looking into it."` | `Message` with `sender_id=REPORTER.id`, `recipient_id=OPERATOR.id` (resolved via prior operator message) | `seed_send_message_data` |
| SM-3 | `REPORT_ONLY_STATUS_HISTORY` | `REPORTER` | `"Any update on this?"` | `Message` with `recipient_id=OPERATOR.id` (resolved via `status_history`) | `seed_send_message_data` |
| SM-4 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `""` | `ValidationError` | `seed_send_message_data` |
| SM-5 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `"   "` (whitespace only) | `ValidationError` | `seed_send_message_data` |
| SM-6 | `REPORT_WITH_PRIOR_MESSAGE` | `UNRELATED_CITIZEN` | `"Hello there."` | `AuthorizationError` | `seed_send_message_data` |
| SM-7 | `REPORT_NO_OPERATOR_INVOLVEMENT` | `REPORTER` | `"Hello, anyone?"` | `ValidationError` (no recipient resolvable) | `seed_send_message_data` |

## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

| TC-ID | password | password_hash | Expected | Fixture |
| :---- | :------- | :------------ | :------- | :------ |
|  |  |  |  |  |

## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

| TC-ID | user | notification_type | title | body | report | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :------- | :------ |
|NOTIF-01|valid user|valid type|"Welcome"|"Profile updated"|None|returns   Notificaton|existing user|
|NOTIF-02|None|valid type|"Test"|"Test body"|None|returns None|none|
|NOTIF-03|valid user|valid type|""|"Body"|None|raises ValidationError|existing user|
|NOTIF-04|valid user|valid type|"Title"|""|None|raises ValidationError|existing user|
|NOTIF-05|valid user|invalid type|"Title"|"Body"|None|raises ValidationError|existing user|

## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
| UP-1 | `SEED_USER` | — | — | — | — | — | Returns the same `User`, all fields unchanged | `seed_update_profile_data` |
| UP-2 | `SEED_USER` | `"anna.v"` | — | — | — | — | Returned `User` has `username == "anna.v"` | `seed_update_profile_data` |
| UP-3 | `SEED_USER` | `"paolo.gialli"` (already used by `OTHER_USER`) | — | — | — | — | `ValidationError` | `seed_update_profile_data` |
| UP-4 | `SEED_USER` | — | `"Annamaria"` | `"Verdi-Rossi"` | — | — | Both `first_name` and `last_name` updated | `seed_update_profile_data` |
| UP-5 | `SEED_USER` | — | — | — | `False` | — | `email_notifications_enabled` flipped to `False` | `seed_update_profile_data` |
| UP-6 | `SEED_USER` | — | — | — | — | `FileStorage("avatar.png", "image/png")` | `profile_picture_path` is non-null | `seed_update_profile_data` |
| UP-7 | `SEED_USER` | `"anna.verdi"` (own current value) | — | — | — | — | Returns user, no error (own username is not a duplicate) | `seed_update_profile_data` |
