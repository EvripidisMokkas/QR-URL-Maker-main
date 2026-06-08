# QR URL Maker

QR URL Maker is a lightweight Flask dashboard for generating, previewing, and
downloading QR codes from one or more web URLs. It accepts newline- or
comma-separated URLs, normalizes missing schemes to `https://`, and keeps a
local history of generated codes.

## Features

- Generate QR codes from one URL or a batch of URLs
- Accept newline- and comma-separated input
- Validate HTTP and HTTPS URLs
- Add `https://` when a URL has no scheme
- Export PNG, JPG/JPEG, SVG, and WEBP images
- Preview and download generated QR codes
- Track local generation history and format statistics
- Clear all generated images and history
- Use the responsive dashboard on desktop and mobile

## Quick Start

### Requirements

- Python 3.9 or newer
- `pip`

### Installation

```bash
git clone <repository-url>
cd QR-URL-Maker-main

python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS or Linux
source .venv/bin/activate
```

Install dependencies and start the application:

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in a browser.

## Usage

1. Enter one or more URLs. Separate them with commas or place one URL on each
   line.
2. Select an export format.
3. Select **Generate QR**.
4. Open or download codes from the QR Code Library.

Input such as `example.com` is stored and encoded as `https://example.com`.
Invalid or unsupported URLs are listed in the dashboard's error section.

Selecting **Clear History** permanently removes all generated QR image files
and resets the local history.

## Project Structure

```text
.
|-- app.py                  # Flask routes, validation, QR generation, storage
|-- requirements.txt        # Python dependencies
|-- templates/
|   `-- index.html          # Server-rendered dashboard
|-- static/
|   |-- css/
|   |   `-- styles.css      # Dashboard styles
|   `-- qrcodes/
|       `-- .gitkeep        # Generated QR output directory
|-- docs/
|   |-- ARCHITECTURE.md     # System design and technical decisions
|   `-- PROJECT_PLAN.md     # Prioritized development roadmap
|-- .gitignore
|-- LICENSE
`-- README.md
```

At startup, the application creates `data/` when needed. Generation history is
stored in `data/qr_records.json`, while image files are written to
`static/qrcodes/`. Both are ignored by Git.

## Configuration

The current application has no environment-based configuration. QR settings,
allowed formats, storage paths, and Flask debug mode are defined in `app.py`.

For local development, run:

```bash
python app.py
```

The built-in Flask development server and `debug=True` are not suitable for
production. Before deploying publicly, disable debug mode, use a production
WSGI server, configure durable storage, and add the security controls described
in the [architecture documentation](docs/ARCHITECTURE.md).

## Development

There is currently no automated test suite. A useful first contribution is to
add unit tests for URL normalization, filename generation, and QR output, plus
route tests for generation, download, and history clearing.

The full sequence of recommended improvements is documented in the
[project plan](docs/PROJECT_PLAN.md).

## Architecture

QR URL Maker is a single-process, server-rendered Flask application. It uses
the local filesystem for generated images and a JSON file for metadata. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for request flows, data design,
constraints, and scaling guidance.

## Contributing

1. Create a branch for your change.
2. Keep changes focused and document user-visible behavior.
3. Add or update tests when a test suite is available.
4. Open a pull request describing the change and how it was verified.

## License

This project is available under the [MIT License](LICENSE).
