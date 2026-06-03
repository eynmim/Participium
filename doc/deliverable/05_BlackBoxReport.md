## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py` 

Prototype: `authenticate(identifier: str, password: str) -> User`

| TC-ID | identifier | password | Expected | Fixture |
| :---- | :--------- | :------- | :------- | :------ |
| AUTH-01 | `"mario.rossi"` | `"CorrectPassword123"` | Returns authenticated `User` | Existing active, email-verified user with username `mario.rossi`; stored hash matches `CorrectPassword123` |
| AUTH-02 | `"mario.rossi@example.com"` | `"CorrectPassword123"` | Returns authenticated `User` | Existing active, email-verified user with email `mario.rossi@example.com`; stored hash matches `CorrectPassword123` |
| AUTH-03 | `"mario.rossi"` | `"WrongPassword"` | `AuthenticationError` | Existing active, email-verified user with username `mario.rossi`; wrong plaintext password |
| AUTH-04 | `"unknown_user"` | `"password123"` | `AuthenticationError` | No user with that username or email |
| AUTH-05 | `""` | `"password123"` | `AuthenticationError` | None |
| AUTH-06 | `"mario.rossi"` | `""` | `AuthenticationError` | Existing active, email-verified user |
| AUTH-07 | `"giulia.ferretti"` | `"CorrectPassword456"` | `AuthenticationError` | Existing user with valid credentials but `is_active = False` |
| AUTH-08 | `"luca.bianchi"` | `"CorrectPassword789"` | `AuthenticationError` | Existing user with valid credentials but `is_email_verified = False` |

## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
| PD-01 | `None` | `None` | None |
| PD-02 | `""` | `None` | None |
| PD-03 | `"2026-04-21T14:30:00"` | Returns `datetime(2026, 4, 21, 14, 30, 0)` | None |
| PD-04 | `"2026-04-21T14:30:00.123456"` | Returns `datetime` with microseconds `123456` | None |
| PD-05 | `"2026-04-21T14:30:00+02:00"` | Returns timezone-aware `datetime` with UTC offset `+02:00` | None |
| PD-06 | `"2026-04-21T14:30:00Z"` | Returns timezone-aware UTC `datetime` | None |
| PD-07 | `"0001-01-01T00:00:00"` | Returns minimum-boundary valid `datetime` | None |
| PD-08 | `"9999-12-31T23:59:59"` | Returns maximum-boundary valid `datetime` | None |
| PD-09 | `"not-a-date"` | `ValueError` | None |
| PD-10 | `"21/04/2026"` | `ValueError` | None |
| PD-11 | `"   "` | `ValueError` | None |
| PD-12 | `"2026-04-21"` | `ValueError` | None |
| PD-13 | `"14:30:00"` | `ValueError` | None |
| PD-14 | `"2026-13-01T00:00:00"` | `ValueError` | None |
| PD-15 | `"2026-01-32T00:00:00"` | `ValueError` | None |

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
| SF-01 | `PENDING_APPROVAL` | `PENDING_APPROVAL` | `True` | None |
| SF-02 | `PENDING_APPROVAL` | `ASSIGNED` | `True` | None |
| SF-03 | `PENDING_APPROVAL` | `REJECTED` | `True` | None |
| SF-04 | `ASSIGNED` | `ASSIGNED` | `True` | None |
| SF-05 | `ASSIGNED` | `IN_PROGRESS` | `True` | None |
| SF-06 | `ASSIGNED` | `SUSPENDED` | `True` | None |
| SF-07 | `ASSIGNED` | `RESOLVED` | `True` | None |
| SF-08 | `IN_PROGRESS` | `IN_PROGRESS` | `True` | None |
| SF-09 | `IN_PROGRESS` | `SUSPENDED` | `True` | None |
| SF-10 | `IN_PROGRESS` | `RESOLVED` | `True` | None |
| SF-11 | `SUSPENDED` | `SUSPENDED` | `True` | None |
| SF-12 | `SUSPENDED` | `IN_PROGRESS` | `True` | None |
| SF-13 | `SUSPENDED` | `RESOLVED` | `True` | None |
| SF-14 | `REJECTED` | `REJECTED` | `True` | None |
| SF-15 | `RESOLVED` | `RESOLVED` | `True` | None |
| SF-16 | `PENDING_APPROVAL` | `RESOLVED` | `ValidationError` | None |
| SF-17 | `ASSIGNED` | `PENDING_APPROVAL` | `ValidationError` | None |
| SF-18 | `IN_PROGRESS` | `REJECTED` | `ValidationError` | None |
| SF-19 | `SUSPENDED` | `ASSIGNED` | `ValidationError` | None |
| SF-20 | `REJECTED` | `IN_PROGRESS` | `ValidationError` | None |
| SF-21 | `RESOLVED` | `SUSPENDED` | `ValidationError` | None |

## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

| TC-ID | reporter | category_id | title | description | latitude | longitude | photos | is_anonymous | Expected | Fixture |
| :---- | :------- | :---------- | :---- | :---------- | :------- | :-------- | :----- | :----------- | :------- | :------ |
| CR-01 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | Returns created `Report` with `status = PENDING_APPROVAL`, `reporter_id = CITIZEN.id`, `is_anonymous = False` | Persisted verified citizen; active category `VALID_CATEGORY_ID`; valid file `PHOTO_A` |
| CR-02 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `True` | Returns created `Report` with `is_anonymous = True` | Same as CR-01 |
| CR-03 | `CITIZEN` | `"10"` | `VALID_TITLE` | `VALID_DESCRIPTION` | `"45.4654"` | `"9.1859"` | `[PHOTO_A]` | `False` | Returns created `Report` with numeric coordinates and `category_id = 10` | Same as CR-01; numeric strings accepted |
| CR-04 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A, PHOTO_B, PHOTO_C]` | `False` | Returns created `Report` with 3 photos | Same as CR-01; all three files valid |
| CR-05 | `CITIZEN` | `None` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Verified citizen exists |
| CR-06 | `CITIZEN` | `"abc"` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Verified citizen exists |
| CR-07 | `CITIZEN` | `UNKNOWN_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | No category with that id |
| CR-08 | `CITIZEN` | `INACTIVE_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Category exists but `is_active = False` |
| CR-09 | `CITIZEN` | `VALID_CATEGORY_ID` | `None` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-10 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `None` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-11 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `None` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-12 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `None` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-13 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `"north"` | `VALID_LONGITUDE` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-14 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `"east"` | `[PHOTO_A]` | `False` | `ValidationError` | Active category exists |
| CR-15 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[]` | `False` | `ValidationError` | Active category exists |
| CR-16 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_NO_FILENAME]` | `False` | `ValidationError` | Active category exists; uploaded file has no filename |
| CR-17 | `CITIZEN` | `VALID_CATEGORY_ID` | `VALID_TITLE` | `VALID_DESCRIPTION` | `VALID_LATITUDE` | `VALID_LONGITUDE` | `[PHOTO_A, PHOTO_B, PHOTO_C, PHOTO_D]` | `False` | `ValidationError` | Active category exists; all four files valid |

## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype: `update_status(report_id: int, operator_name: str, next_status_value: str, note: str | None = None) -> Report`

| TC-ID | report_id | operator_name | next_status_value | note | Expected | Fixture |
| :---- | :-------- | :------------ | :---------------- | :--- | :------- | :------ |
| US-01 | `REPORT_PENDING_ID` | `OPERATOR_USER_NAME` | `"Assigned"` | — | Returns updated `Report` with `status == "Assigned"` | Existing report in `Pending Approval`; existing operator |
| US-02 | `REPORT_PENDING_ID` | `OPERATOR_USER_NAME` | `"Rejected"` | `"Duplicate report"` | Returns updated `Report` with `status == "Rejected"` and rejection reason set | Existing report in `Pending Approval`; existing operator |
| US-03 | `REPORT_ASSIGNED_ID` | `OPERATOR_USER_NAME` | `"In Progress"` | — | Returns updated `Report` with `status == "In Progress"` | Existing report in `Assigned`; existing operator |
| US-04 | `REPORT_IN_PROGRESS_ID` | `OPERATOR_USER_NAME` | `"Suspended"` | — | Returns updated `Report` with `status == "Suspended"` | Existing report in `In Progress`; existing operator |
| US-05 | `REPORT_SUSPENDED_ID` | `ADMIN_USER_NAME` | `"Resolved"` | — | Returns updated `Report` with `status == "Resolved"` | Existing report in `Suspended`; existing admin |
| US-06 | `REPORT_PENDING_ID` | `CITIZEN_USER_NAME` | `"Assigned"` | — | `AuthorizationError` | Existing report in `Pending Approval`; existing citizen |
| US-07 | `UNKNOWN_REPORT_ID` | `ADMIN_USER_NAME` | `"Assigned"` | — | `NotFoundError` | No report exists with that id |
| US-08 | `REPORT_PENDING_ID` | `ADMIN_USER_NAME` | `"NotARealStatus"` | — | `ValidationError` | Existing report in `Pending Approval` |
| US-09 | `REPORT_PENDING_ID` | `OPERATOR_USER_NAME` | `"Rejected"` | `None` | `ValidationError` | Existing report in `Pending Approval` |
| US-10 | `REPORT_PENDING_ID` | `OPERATOR_USER_NAME` | `"Rejected"` | `""` | `ValidationError` | Existing report in `Pending Approval` |
| US-11 | `REPORT_PENDING_ID` | `OPERATOR_USER_NAME` | `"Resolved"` | — | `ValidationError` | Existing report in `Pending Approval` |
| US-12 | `REPORT_REJECTED_ID` | `ADMIN_USER_NAME` | `"In Progress"` | — | `ValidationError` | Existing report in `Rejected` |

## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`

| TC-ID | category_id | status | date_from | date_to | sort | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ |
| PR-01 | — | — | — | — | default | Returns all 3 public reports as `list[Report]` | `seed_list_public_reports_data` |
| PR-02 | `CATEGORY_ID_SEWERAGE` | — | — | — | default | Returns the 2 sewerage reports only | `seed_list_public_reports_data` |
| PR-03 | `UNKNOWN_CATEGORY_ID` | — | — | — | default | Returns `[]` | `seed_list_public_reports_data` |
| PR-04 | — | `RESOLVED` | — | — | default | Returns the 2 resolved reports only | `seed_list_public_reports_data` |
| PR-05 | — | `REJECTED` | — | — | default | Returns `[]` | `seed_list_public_reports_data` |
| PR-06 | — | — | `TIMESTAMP_MID` | — | default | Returns only reports with `created_at >= TIMESTAMP_MID` | `seed_list_public_reports_data` |
| PR-07 | — | — | — | `TIMESTAMP_MID` | default | Returns only reports with `created_at <= TIMESTAMP_MID` | `seed_list_public_reports_data` |
| PR-08 | — | — | `TIMESTAMP_MID` | `TIMESTAMP_MID` | default | Returns exactly the report created at `TIMESTAMP_MID` | `seed_list_public_reports_data` |
| PR-09 | — | — | `TIMESTAMP_NEW` | `TIMESTAMP_OLD` | default | Returns `[]` | `seed_list_public_reports_data` |
| PR-10 | — | — | — | — | `"asc"` | Returns reports ordered oldest → newest | `seed_list_public_reports_data` |
| PR-11 | — | — | — | — | `"desc"` | Returns reports ordered newest → oldest | `seed_list_public_reports_data` |
| PR-12 | — | — | — | — | *(default)* | Same order as explicit `"desc"` | `seed_list_public_reports_data` |
| PR-13 | `CATEGORY_ID_SEWERAGE` | `RESOLVED` | `TIMESTAMP_MID` | `TIMESTAMP_NEW` | `"asc"` | Returns exactly one report satisfying all filters | `seed_list_public_reports_data` |

## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

| TC-ID | report | sender | body | Expected | Fixture |
| :---- | :----- | :----- | :--- | :------- | :------ |
| SM-01 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `"Need more details about the location."` | Returns `Message` with `sender_id = OPERATOR.id`, `recipient_id = REPORTER.id` | `seed_send_message_data` |
| SM-02 | `REPORT_WITH_PRIOR_MESSAGE` | `REPORTER` | `"Thanks for looking into it."` | Returns `Message` with `sender_id = REPORTER.id`, `recipient_id = OPERATOR.id` | `seed_send_message_data` |
| SM-03 | `REPORT_ONLY_STATUS_HISTORY` | `REPORTER` | `"Any update on this?"` | Returns `Message` with `recipient_id = OPERATOR.id` resolved from status history | `seed_send_message_data` |
| SM-04 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `""` | `ValidationError` | `seed_send_message_data` |
| SM-05 | `REPORT_WITH_PRIOR_MESSAGE` | `OPERATOR` | `"   "` | `ValidationError` | `seed_send_message_data` |
| SM-06 | `REPORT_WITH_PRIOR_MESSAGE` | `UNRELATED_CITIZEN` | `"Hello there."` | `AuthorizationError` | `seed_send_message_data` |
| SM-07 | `REPORT_NO_OPERATOR_INVOLVEMENT` | `REPORTER` | `"Hello, anyone?"` | `ValidationError` | `seed_send_message_data` |

## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

| TC-ID | password | password_hash | Expected | Fixture |
| :---- | :------- | :------------ | :------- | :------ |
| VP-01 | `"CorrectPassword123"` | `HASH_FOR_CORRECT_PASSWORD` | `True` | Hash fixture corresponding to plaintext `"CorrectPassword123"` |
| VP-02 | `"WrongPassword123"` | `HASH_FOR_CORRECT_PASSWORD` | `False` | Same hash fixture as VP-01 |
| VP-03 | `""` | `HASH_FOR_CORRECT_PASSWORD` | `False` | Same hash fixture as VP-01 |
| VP-04 | `"CorrectPassword123"` | `""` | `False` | None |
| VP-05 | `""` | `""` | `False` | None |
| VP-06 | `"correctpassword123"` | `HASH_FOR_CORRECT_PASSWORD` | `False` | Same hash fixture as VP-01; case-sensitive mismatch |
| VP-07 | `"CorrectPassword123"` | `MALFORMED_HASH` | `False` | Malformed/unsupported stored hash string |

## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

| TC-ID | user | notification_type | title | body | report | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :------- | :------ |
| NOTIF-01 | `VALID_USER` | `SYSTEM` | `"Welcome"` | `"Profile updated successfully"` | `None` | Returns `Notification` linked to `VALID_USER`, no report | Existing persisted `VALID_USER` |
| NOTIF-02 | `VALID_USER` | `STATUS_CHANGE` | `"Report updated"` | `"Your report status changed to In Progress"` | `VALID_REPORT` | Returns `Notification` linked to `VALID_USER` and `VALID_REPORT` | Existing persisted `VALID_USER` and `VALID_REPORT` |
| NOTIF-03 | `VALID_USER` | `MESSAGE` | `"New message"` | `"The operator sent you a message"` | `VALID_REPORT` | Returns `Notification` of type `MESSAGE` | Existing persisted `VALID_USER` and `VALID_REPORT` |
| NOTIF-04 | `None` | `SYSTEM` | `"Test"` | `"Test body"` | `None` | Returns `None` | None |

## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
| UP-01 | `SEED_USER` | — | — | — | — | — | Returns same `User`, all fields unchanged | `seed_update_profile_data` |
| UP-02 | `SEED_USER` | `"anna.v"` | — | — | — | — | Returned `User` has `username == "anna.v"` | `seed_update_profile_data` |
| UP-03 | `SEED_USER` | `"paolo.gialli"` | — | — | — | — | `ValidationError` | `seed_update_profile_data`; `OTHER_USER.username = "paolo.gialli"` |
| UP-04 | `SEED_USER` | — | `"Annamaria"` | `"Verdi-Rossi"` | — | — | Both `first_name` and `last_name` updated | `seed_update_profile_data` |
| UP-05 | `SEED_USER` | — | — | — | `False` | — | `email_notifications_enabled` becomes `False` | `seed_update_profile_data` |
| UP-06 | `SEED_USER` | — | — | — | — | `FileStorage("avatar.png", "image/png")` | `profile_picture_path` becomes non-null | `seed_update_profile_data` |
| UP-07 | `SEED_USER` | `"anna.verdi"` | — | — | — | — | Returns user, no error | `seed_update_profile_data` |