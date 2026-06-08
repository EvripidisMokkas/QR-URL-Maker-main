# Architecture

## Overview

QR URL Maker is a small, server-rendered Flask application. A single Python
process handles HTTP requests, validates URL input, generates QR image files,
stores generation metadata in JSON, and renders the dashboard.

The design favors a simple local setup over distributed operation. It is a
good fit for personal use, demonstrations, and small trusted deployments.

## System Context

```text
Browser
  |
  | HTTP form submissions and downloads
  v
Flask application (`app.py`)
  |-- URL normalization and validation
  |-- QR generation through `qrcode` and Pillow
  |-- Dashboard rendering through Jinja
  |
  |-- `data/qr_records.json`     generation metadata
  `-- `static/qrcodes/*`         generated image files
```

There are no external services, databases, background workers, or client-side
application frameworks.

## Components

### Application Layer

`app.py` owns the entire backend:

- Initializes Flask and local storage directories.
- Defines the supported export formats.
- Loads and saves generation records.
- Normalizes and validates URLs.
- Builds deterministic output filenames.
- Generates raster and SVG QR codes.
- Calculates dashboard statistics.
- Handles generation, download, and clear-history routes.

### Presentation Layer

`templates/index.html` is a Jinja template rendered by Flask. It contains the
generation form, error display, statistics, and QR library.

`static/css/styles.css` provides the responsive dashboard styling. The
application uses no JavaScript.

### Persistence Layer

Persistence is intentionally file-based:

- `data/qr_records.json` contains a JSON array of generation records.
- `static/qrcodes/` contains generated QR image files.

Each record has this shape:

```json
{
  "url": "https://example.com",
  "format": "png",
  "filename": "qr_100680ad546ce6a5.png",
  "created_at": "2026-06-08 12:00:00"
}
```

Output filenames use the first 16 hexadecimal characters of a SHA-256 hash of
the normalized URL. The selected format determines the extension. Generating
the same URL in the same format overwrites the image file but appends another
history record.

## HTTP Routes

| Method | Route | Responsibility |
| --- | --- | --- |
| `GET` | `/` | Load records, calculate statistics, and render the dashboard |
| `POST` | `/` | Parse input, validate URLs, generate images, save records, and render results |
| `GET` | `/download/<filename>` | Download a generated image from the output directory |
| `POST` | `/clear` | Delete generated images, reset records, and redirect home |

## Generation Flow

```text
User submits URLs
  -> split input by lines and commas
  -> trim and normalize each URL
  -> reject non-HTTP(S) or malformed input
  -> generate QR image in selected format
  -> append metadata record
  -> save all records to JSON
  -> reload records and render the dashboard
```

QR codes use medium error correction, a box size of 10, and a border of 4.
Raster images are generated through Pillow. SVG output uses
`qrcode.image.svg.SvgPathImage`.

## Key Decisions

### Server-Rendered UI

A server-rendered page keeps the application easy to understand and deploy.
The tradeoff is that generation reloads the full page and offers no asynchronous
progress for large batches.

### Local JSON and File Storage

Local files avoid database setup and keep generated images directly
downloadable. The tradeoff is limited concurrency, weak recovery guarantees,
and dependence on a persistent local disk.

### Deterministic Filenames

Hash-based filenames avoid exposing raw URLs and make names filesystem-safe.
They also cause repeated generation of the same URL and format to share one
physical image while retaining duplicate metadata records.

## Constraints and Risks

- JSON writes are not locked or atomic. Concurrent requests can lose or
  corrupt history updates.
- `load_records()` handles malformed JSON but not other filesystem errors.
- Generated files and JSON records can become inconsistent after partial
  failures or manual file changes.
- The clear-history action has no confirmation, authentication, or CSRF
  protection.
- The download route relies on Flask's safe file-serving behavior but has no
  authorization boundary.
- URL validation checks syntax and scheme only; it does not verify domain
  reachability.
- Batch size and input length are unrestricted.
- Debug mode is enabled when launching `app.py`.
- No automated tests currently protect behavior.

## Production Evolution

For a public or multi-user deployment:

1. Move configuration out of source and disable debug mode.
2. Add automated tests and CI.
3. Add CSRF protection, request-size limits, rate limiting, and authentication
   where appropriate.
4. Replace JSON metadata with a transactional database.
5. Store generated images in durable object storage or regenerate them on
   demand.
6. Run behind a production WSGI server and reverse proxy.
7. Add structured logging, health checks, metrics, and backup policies.

## Testing Strategy

A balanced test suite should include:

- Unit tests for URL normalization, filename creation, statistics, and record
  loading behavior.
- QR generation tests for every supported format.
- Flask route tests for successful generation, mixed valid/invalid batches,
  downloads, and history clearing.
- Filesystem isolation through temporary directories.
- Browser-level smoke tests for the main generation and download workflow.

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the recommended implementation order.
