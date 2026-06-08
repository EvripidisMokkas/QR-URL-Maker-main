# Project Plan

## Purpose

This plan guides QR URL Maker from a useful local utility toward a reliable,
maintainable application. Priorities are ordered by risk reduction and user
value. Each milestone should remain small enough to review and release
independently.

## Current State

The application already supports batch URL input, HTTP/HTTPS validation,
multiple image formats, local history, previews, downloads, statistics, and
history clearing. It has a compact codebase and no external infrastructure.

The main gaps are automated testing, configurable runtime behavior, safer
persistence, and production security.

## Milestone 1: Establish a Reliable Baseline

**Goal:** Make current behavior testable and reproducible.

- Pin or constrain dependency versions.
- Add a test framework and temporary-storage fixtures.
- Cover URL normalization, filename creation, statistics, and record loading.
- Cover all routes and supported image formats.
- Add continuous integration for tests and basic linting.
- Document supported Python versions.

**Exit criteria:** A clean checkout can install dependencies and pass the full
test suite in CI without writing generated data into the repository.

## Milestone 2: Configuration and Operational Safety

**Goal:** Separate development defaults from deployable settings.

- Introduce an application factory and environment-based configuration.
- Make debug mode opt-in.
- Configure storage paths, request-size limits, and allowed formats.
- Add structured logging and clear error handling for filesystem failures.
- Add a health endpoint for deployment checks.
- Document development and production startup commands.

**Exit criteria:** The app runs in development and production configurations
without source edits and reports storage failures clearly.

## Milestone 3: Data Integrity and Security

**Goal:** Protect history and destructive actions.

- Replace JSON records with SQLite and schema migrations.
- Make image creation and metadata persistence consistent on failure.
- Prevent duplicate history rows or explicitly model repeat generations.
- Add CSRF protection to POST actions.
- Add a confirmation step for clearing history.
- Add rate limits and batch/input-size limits.
- Review download behavior and add authorization if the app becomes multi-user.

**Exit criteria:** Concurrent requests do not lose records, destructive actions
are protected, and abuse limits are enforced.

## Milestone 4: User Experience

**Goal:** Improve common generation and library workflows.

- Preserve submitted input after validation errors.
- Show per-URL success and error results.
- Add copy-link and bulk-download actions.
- Add search, filtering, sorting, and record deletion.
- Improve accessibility, keyboard navigation, and screen-reader labels.
- Add optional QR customization with safe defaults.

**Exit criteria:** Users can manage larger libraries and recover from invalid
batch entries without re-entering valid input.

## Milestone 5: Deployment and Scale

**Goal:** Support durable hosted deployments when demand requires it.

- Add a production WSGI server and container configuration.
- Add object storage support for generated images.
- Introduce background jobs for large batches.
- Add metrics, retention policies, backups, and cleanup jobs.
- Perform load and security testing.

**Exit criteria:** The service can be deployed with durable storage, monitored,
backed up, and scaled beyond one process.

## Near-Term Backlog

The highest-value next tasks are:

1. Add unit and route tests.
2. Pin dependency ranges.
3. Move debug mode and storage paths into configuration.
4. Preserve form input and report generation results per URL.
5. Add CSRF protection and confirmation for history clearing.

## Out of Scope for Now

These features should wait until core reliability work is complete:

- User accounts and shared workspaces
- Analytics for QR scans
- URL shortening or redirect hosting
- Native mobile applications
- Complex visual QR design tools

Keeping these out of scope preserves the project's strength as a focused QR
generation utility.
