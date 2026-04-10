# Running Worklog — Week of March 2, 2026

---

## Friday, March 6

1. **Fixed `working_duration` in Attendance History API** — Resolved the issue where `work_duration` in attendance history was returning static data. Root cause: a constant value in response mapping was overriding the actual calculated duration. Applied code fix in EmployeeService to override the constant. Verified with empid `30816` — confirmed dynamic `working_time` values returned correctly (e.g., "3:54", "5:56", "6:00").

2. **Deployed Holiday List Feature to CMS** — Completed holiday list implementation and pushed to production. Created menu entry under `settings/holidays` in CMS admin panel. Deployed CMS with holiday list support enabled.

3. **Fluentd Logging — API Transaction Logs & Token Details** — Got Fluentd `api_trans_logs` working successfully. Identified `token_details` not pushing correctly — coordinated with Bindu Sagar to investigate logs. Confirmed token payload was being sent correctly from our end with proper `loggerId`, `requestId`, `sessionId`.

4. **Notification Template Screen Development** — Built notification template UI screen using Cursor AI with the `FEATURE_TEMPLATE.md` approach. Completed CRUD operations with Arabic support and image handling.

5. **Token Changes — x-lid JWT Implementation** — Implemented token changes without `x-lid` using old JWT token format for backward compatibility.

6. **Promotions Menu Planning & AI Workflow Discussion** — Received requirement to add Promotions as a separate menu item alongside notification templates. Discussed AI-assisted development approach with team lead — shared `FEATURE_TEMPLATE.md` approach. Agreed to use same for promotions creation.

---

## Monday, March 9

*(includes Saturday March 7 + Sunday March 8 work)*

1. **ERPUtil Spring Boot Migration (Major Refactoring)** — Converted the entire `erp_integration_util` library from standalone utility to Spring Boot auto-configuration. Decomposed monolithic 849-line `ERPUtil.java` into 6 modular classes (`ErpFormatService`, `ErpHeaderUtils`, `ErpPayloadUtils`, `ErpRoleResolver`, `ErpStringUtils`, `CommonERPExecution`). Added `ErpAutoConfiguration`, `ErpProperties`, `DbConnectionProperties`. Removed legacy `CommonERPExecution.java` from both EmployeeService (-755 lines) and AuthAPI (-655 lines), replaced with Spring Boot DI via new `ErpConfigBridge.java` and `GlobalExceptionHandler.java`. Net result: -2,229 lines of cleanup across 15+ files.

2. **Promotions Module — Full Stack Implementation (NEW)** — **AdminUI**: Created `promotions.service.ts` (58 lines), `promotion-editor.component` (HTML 99, TS 155), `promotions-list.component` (HTML 173, TS 170) = +671 lines. **CMS Backend**: Created `HrappPromotionsController` (+62), `HrappPromotionsDao` (+32), `HrappPromotionsDaoImpl` (+252), `HrappPromotionData` POJO (+77), `HrappPromotionsService` (+26), `HrappPromotionsScheduler` (+26), `HrappPromotionsServiceImpl` (+544) = +1,081 lines. Defined statuses: Draft=0, Submitted=1, Approved=2.

3. **Audit Logging & Logging Infrastructure Overhaul** — Implemented comprehensive audit logging across AdminAPI and CMS — refactored `AppLogger`, reworked `AuditLogRepository`, updated `BannerDownloadController`, `CmsMenuServiceImpl`, `GlobalSettingServiceImpl`, `UserServiceImpl`. Removed local `AppLogger` classes, enhanced `log4j2.xml` configs across all environments. Rewrote logging in common_utils — major overhaul of `AppLogger`, `FluentdLogger`, `RequestInfo`. Consolidated log suppression into main `application.properties`. Total: 500+ lines changed across all services.

4. **Read-All Notifications + Payslip Date Format + Feedback Tabs** — Created `NotificationService.java` (+42 lines), expanded `NotificationRepository` (+80 lines), added read-all endpoint (+18 lines), added payslip date formatting (+43 lines) = +160 lines in EmployeeService. Restructured feedback screen in AdminUI with 2 tabs (Feedback + Wishes). Updated `TokenService` in AuthAPI. Deployed and confirmed with Siva.

5. **DB Connection Pool Fixes & Application Bootstrap** — Added `PoolWarmupConfig.java` in AdminAPI (+25 lines). Added connection pool management methods (+96 lines) across ERPUtil classes. Enhanced `DatabaseService` in common_utils (+15 lines). Refactored `ResponseSignatureFilter` in EmployeeService. Expanded `AppApplication.java` bootstrap configuration across AdminAPI (+95), AuthAPI (+49), EmployeeService (+91), CMS (+90 lines).

6. **Attendance Mapping Seeds & DB Client Fixes** — Added `attendance_mappings.sql` (+38 lines) for ERP attendance API mappings. Added 28 lines to `CommonERPExecution` for attendance execution logic. Enhanced `DBClientServiceImpl` in CMS backend (+27 lines). Added DB client UI elements and routing in AdminUI.

7. **Common Library Update & Menu Changes** — Updated shared `digitral-common-library-1.0.6.jar` across all services. Attempted cache optimization with `CacheClient.java` — tested and reverted. Updated menu API endpoint in AdminUI and CMS controller. Enabled holidays menu in CMS.

---

## Tuesday, March 10

1. **DB Client Screen — Major UI Overhaul** — Complete redesign of DB Client component in AdminUI. HTML reworked (+441 lines), SCSS completely rewritten (+1,124 lines), TypeScript expanded (+547 lines). Created new `db-client.service.ts`. Added follow-up refinements (+215/-105) and additional business logic (+63 lines). Total: +2,152 lines across 3 iterations.

2. **Employee Attendance Summary — Backend Logic** — Added 109 lines of attendance summary calculation logic to `EmployeeService.java`. Implemented the MSSQL query for date-level summary with TotalEmployees, PresentInOffice, LateEntry, WorkFromHome, OnLeave, Absent parameters using `[Biostar_TA].[dbo].[Ooredoo_View]` table.

3. **Firebase Processor — Project Setup & Investigation** — Imported full Firebase processor codebase from superapp (181 files, +8,178 lines). Includes `ActiveMQClient`, `FirebaseprocessorThread`, `Firebaseprocessor`, Maven/Docker/CloudBuild configs. Tested Firebase Cloud Messaging V1 API — generated OAuth2 access token successfully but encountered `THIRD_PARTY_AUTH_ERROR` (401). Diagnosed: Cloud Messaging API may not be enabled for the `ooredoo-people` Google Cloud project. Built Java test stub `FirebaseTest.java`.

4. **QR Code Profile API — Requirement & Planning** — Received requirement to create base64-encoded employee profile object and assign to the `qrcode` field in `employee/profile` API. Required to encode complete data object (empid, mobileno, firstname, lastname, displayname, designation, department, etc.).

5. **CMS DB Client Backend Enhancements** — Updated `DBClientServiceImpl.java` in CMS backend with multiple refinements (+28 lines total across iterations).

---

## Wednesday, March 11

1. **Firebase Notification System — End-to-End Implementation (MAJOR, 4 services)** — **Firebase Processor**: Major rewrite — created `FailureLogger.java` (+213), `FirebaseBulkSender.java` (+320), `FirebaseTest.java` (+87). Removed 5 legacy classes. Modernized `FirebaseprocessorThread`, `Logger`, `PushMessage`, `ActiveMQClient`. Added deployment configs for all envs. +1,783/-4,605 lines. **EmployeeService**: Added JMS/ActiveMQ integration — `JmsConfig.java` (+39), `PushNotificationQueueService.java` (+48), DTOs (+28), expanded notification controller (+69) = +309 lines. **CMS Backend**: Created Notification Failures module (Controller/Dao/DaoImpl/Service/ServiceImpl), Registrations module (full CRUD), expanded Promotions scheduler = +1,279 lines across 22 files. **AdminUI**: Created 3 new UI modules (Notification Failures + detail modal, Registrations + devices modal), new services = +1,542 lines across 25 files.

2. **Push Notifications CMS Screen (NEW)** — **AdminUI**: Created `push-notifications.service.ts` (+47), `push-notifications-list.component` (HTML +139, TS +153) = +363 lines. **CMS Backend**: Created full module — Controller (+25), Dao (+9), DaoImpl (+137), Service (+10), ServiceImpl (+89) = +286 lines across 9 files.

3. **QR Code Profile API & CivilID STRING Fix** — Added base64-encoded employee profile object to `qrcode` field in employee/profile API (+20 lines in `EmployeeService.java`). Verified with empid `0143` — confirmed complete data object encoded. Fixed CivilID returning as integer — added STRING and INTEGER transformer options to `DynamicJsonTransformer` in ERPUtil. Deployed and confirmed `civilid: "276091100097"` returned as string.

4. **Promotion Counts + Attendance Summary API Completion** — Added promotion count tracking in UI and backend (+96 lines). Completed and verified attendance summary API: `GET /api/v1/employee/attendancesummary?punch_date=010125` returning TotalEmployees (1926), PresentInOffice (237), LateEntry (155), Absent (1658). Fixed notification get-all query in `NotificationRepository`.

5. **Manager Pending Actions + Banner Infinite Scroll + Menu Arabic** — Added new `/api/v1/employee/mgrpendingactions` endpoint (+5 lines controller, +8 lines service) with ERP execution support. Fixed banner listing — implemented infinite scroll in `banners-list.component` (+80 lines). Added Arabic description field to menu management.

6. **Full i18n Translation Pass** — Completed internationalization across 25 files — added 115+ translation keys to `en.json`, converted hardcoded strings to translation pipe across all CMS modules (banners, API mappings, feedbacks, format configs, notification failures, promotions, push notifications, registrations). +461/-376 lines.

7. **CMS Dashboard Module (NEW)** — Created new `DashboardController` (+51 lines) and `DashboardService` (+196 lines) with dashboard data aggregation logic. Added ERP integration utils dependency to CMS pom.xml. Discussed open points: department-wise users (use registration table, show Android/iOS split), holiday list without empid, upcoming events (deferred).

---

## Thursday, March 12

1. **CMS Dashboard — Late Check In Today Grid (NEW)** — Added a new "Late Check In Today" employee details grid on the dashboard, displayed side-by-side with the WFH Employees grid. Shows Name, Emp ID, and First Check-in time for employees whose first punch is after 10:00 AM. Grid header displays a "Data Refresh" timestamp pulled from `reports_config.job_audit_log` (last successful `attendance_logs` ETL run). Created full-stack: backend endpoint `/cmsapi/dashboard/late-checkins` + `/cmsapi/dashboard/data-refresh-time`, frontend grid with shimmer/no-data states, SCSS styles, i18n keys. Added API mapping SQL for `latecheckin` in both `seed_hrapp_api_mappings_generated.sql` and `attendance_mappings.sql`.

2. **CMS Dashboard — MSSQL Direct Query Integration** — Configured direct MSSQL connectivity from CMS service instead of routing through ERP util for late check-in data. Added `mssqlDataSource` and `mssqlJdbcTemplate` beans in `DataSourceConfig.java` using `@Value` with existing `mssql.db.*` properties (URL, username, password). Fixed startup failure caused by initial `@ConfigurationProperties("spring.datasource.mssql")` approach — external production config at `/apps/digitral/deployments/hrapp/cmsservice/application.properties` didn't have those properties. Solution uses properties already present across all env configs (dev, stag, prod). MSSQL JDBC driver (`mssql-jdbc-12.6.1.jre11`) already in `pom.xml`.

3. **CMS Dashboard — sessionStorage Caching** — Implemented browser-side caching for all dashboard API responses using `sessionStorage`. Cache keyed by date and endpoint (format: `dashboard_cache_{date}_{endpoint}`). On first dashboard load, data served from cache if available. On Refresh button click or date picker change, all dashboard cache entries are cleared and fresh data is fetched from APIs. Each `fetch*` method checks cache before API call, and stores response in cache after successful fetch.

4. **CMS Dashboard — Renamed Birthday/Anniversary Section** — Updated i18n key `BIRTHDAY_USERS` from "Birthday / Anniversary" to "Upcoming Birthday / Anniversary" in `en.json`. No template changes needed — existing `{{ "TEXT.BIRTHDAY_USERS" | translate }}` pipe handles it.

5. **CMS Dashboard — Data Refresh Time with AM/PM Format** — Backend queries `reports_config.job_audit_log` for the latest successful `attendance_logs` job `completed_at` timestamp via `secondJdbcTemplate` (MySQL). Frontend `formatRefreshTime()` displays in 12-hour format with AM/PM (e.g., "12-Mar-2026 12:56 PM"). Also added `formatPunchTime()` for the late check-in first punch time column.

6. **Backend: DashboardController + DashboardService Expansion** — Added 2 new POST endpoints to `DashboardController.java`: `/late-checkins` (accepts `punch_date` in body) and `/data-refresh-time`. `DashboardService.getLateCheckins()` runs parameterized MSSQL query directly via `mssqlJdbcTemplate` against `[Biostar_TA].[dbo].[Ooredoo_View]`. `DashboardService.getLastDataRefreshTime()` runs MySQL query via `secondJdbcTemplate` against `reports_config.job_audit_log`. Added 2 new endpoints to `endpoints.service.ts` in AdminUI.

7. **Attendance Summary API — Lowercase Keys & Single Object Response** — Refactored `EmployeeService.java` to convert attendance summary response keys from PascalCase (`PresentInOffice`, `LateEntry`, etc.) to lowercase (`presentinoffice`, `lateentry`, etc.) in Java mapping layer. Unwrapped single-object array so `data` returns a flat object instead of `[object]`. Endpoint: `GET /api/v1/employee/attendancesummary?punch_date=DDMMYY`.

8. **Late Check-in API — EmployeeService Endpoint (NEW)** — Created `GET /api/v1/employee/latecheckin?punch_date=DDMMYY` endpoint in EmployeeService via MSSQL query against `[Biostar_TA].[dbo].[Ooredoo_View]`. Returns employees whose first punch is after 10:00 AM with `empid` (renamed from `UserID`), `employeename`, and `firstpunch` (formatted `dd-MMM-yyyy HH:mm:ss`). Added API mapping SQL in `attendance_mappings.sql` and `seed_hrapp_api_mappings_generated.sql`. Added ERPUtil caching support. Also made `empid` optional on `/api/v1/employee/holidays` endpoint.

9. **Edit Banner — Multi-Bug Fix (AdminUI + CMS + AuthAPI)** — Fixed 8 bugs in banner editing flow: (A) action type fields hidden on load — `updateVisibility()` not called after loading details; (B) project field overwritten in edit mode due to race between `loadProjects()` and `loadBannerDetails()`; (C) CMS `manageBanners` silent failure when session is null; (D) project dropdown Integer/string type mismatch; (E) status dropdown type coercion; (F) `datetime-local` input date format mismatch. Files: `banner-configuration.component.ts`, `BannersServiceImpl.java`.

10. **Banner Download API — JWT + Query Params Fix (AuthAPI)** — Fixed banner download endpoint to accept `language`, `preview`, `icon` query parameters. Language read from headers when not provided (default `en`). JWT bearer token made mandatory for banner download via `JWTAuthorizationFilter`. Files: `OnboardingController.java`, `OnboardingService.java`, `JWTAuthorizationFilter.java`.

11. **DB Client — Oracle PL/SQL Support & Schema Autocomplete (MAJOR)** — Added PL/SQL anonymous block execution in DB Client with `DBMS_OUTPUT` capture via `executePlsqlBlock()`. Added `DESCRIBE`/`SHOW` support for Oracle and MSSQL with `transformSqlForDialect()`. Implemented Monaco autocomplete for table/column name suggestions with `POST /cmsapi/dbclient/schema-metadata` endpoint. Added SQL*Plus command stripping (`SET SERVEROUTPUT ON`, etc.) via `stripSqlPlusCommands()`. Created `plsql_scripts` table DDL and seed data for GetPayslip and getEmployeesOffThisWeek scripts. Operation dropdown removed (always auto-detected). Files: `DBClientServiceImpl.java`, `DBClientController.java`, `DBClientService.java`, `plsql_scripts.sql`, frontend DB client components.

---

## Week Summary

| Day | Theme | Key Deliverables |
|-----|-------|-----------------|
| **Fri, Mar 6** | Bug Fixes & Features | Attendance history fix, holiday list deployment, Fluentd logging, notification templates |
| **Mon, Mar 9** | Infrastructure & Foundation | ERPUtil Spring Boot migration, Promotions full stack, audit logging overhaul, read-all notifications, DB pool fixes |
| **Tue, Mar 10** | UI & Firebase Setup | DB Client major redesign, attendance summary backend, Firebase processor setup & investigation |
| **Wed, Mar 11** | Feature Delivery | Firebase notifications E2E, Push Notifications screen, QR profile, CMS Dashboard, CivilID fix, i18n, mgr pending actions |
| **Thu, Mar 12** | Dashboard & Stability | Dashboard late check-in grid, MSSQL direct integration, sessionStorage caching, banner edit/download fixes, DB Client PL/SQL & autocomplete, attendance API refactoring |

### Top Achievements
1. **ERPUtil Spring Boot Migration** — Decomposed monolith into modular auto-configured library (-2,229 lines net cleanup)
2. **Firebase Notification Pipeline** — End-to-end implementation across 4 services (processor, employee, CMS, UI)
3. **4 New CMS Screens** — Promotions, Notification Failures, Push Notifications, Dashboard (all full-stack)
4. **DB Client Complete Redesign** — +2,152 lines of new UI with comprehensive functionality, PL/SQL support, schema autocomplete
5. **Attendance APIs** — History fix, summary with lowercase keys, late check-in endpoint, MSSQL direct query from CMS
6. **Banner Edit Multi-Bug Fix** — Resolved 8 bugs in banner editing flow across AdminUI, CMS, and AuthAPI
