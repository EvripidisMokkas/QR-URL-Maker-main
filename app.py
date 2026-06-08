from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime
from collections import Counter
import hashlib
import json

import qrcode
import qrcode.image.svg
from flask import Flask, request, render_template, url_for, send_from_directory, redirect


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "static" / "qrcodes"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

RECORDS_FILE = DATA_DIR / "qr_records.json"

ALLOWED_FORMATS = ["png", "jpg", "jpeg", "svg", "webp"]


def load_records():
    if not RECORDS_FILE.exists():
        return []

    try:
        with open(RECORDS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return []


def save_records(records):
    with open(RECORDS_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def normalize_url(raw_url: str):
    url = raw_url.strip()

    if not url:
        return None, "Empty URL"

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ["http", "https"]:
        return None, "Only HTTP and HTTPS URLs are allowed"

    if not parsed.netloc:
        return None, "URL must contain a valid domain name"

    return url, None


def create_filename(url: str, export_format: str):
    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]

    if export_format == "jpeg":
        extension = "jpg"
    else:
        extension = export_format

    return f"qr_{url_hash}.{extension}"


def generate_qr_code(url: str, export_format: str):
    export_format = export_format.lower()

    if export_format not in ALLOWED_FORMATS:
        export_format = "png"

    filename = create_filename(url, export_format)
    file_path = OUTPUT_DIR / filename

    if export_format == "svg":
        factory = qrcode.image.svg.SvgPathImage

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
            image_factory=factory,
        )

        qr.add_data(url)
        qr.make(fit=True)

        image = qr.make_image()
        image.save(str(file_path))

    else:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )

        qr.add_data(url)
        qr.make(fit=True)

        image = qr.make_image(fill_color="black", back_color="white")

        if hasattr(image, "get_image"):
            image = image.get_image()

        if export_format in ["jpg", "jpeg"]:
            image = image.convert("RGB")
            image.save(str(file_path), format="JPEG", quality=95)

        elif export_format == "webp":
            image = image.convert("RGB")
            image.save(str(file_path), format="WEBP", quality=95)

        else:
            image.save(str(file_path), format="PNG")

    return filename


def build_dashboard_stats(records):
    format_counter = Counter(record["format"] for record in records)

    return {
        "total": len(records),
        "png": format_counter.get("png", 0),
        "jpg": format_counter.get("jpg", 0) + format_counter.get("jpeg", 0),
        "svg": format_counter.get("svg", 0),
        "webp": format_counter.get("webp", 0),
    }


@app.route("/", methods=["GET", "POST"])
def home():
    errors = []
    selected_format = "png"

    records = load_records()

    if request.method == "POST":
        raw_input = request.form.get("urls", "")
        selected_format = request.form.get("format", "png").lower()

        urls = []

        for line in raw_input.splitlines():
            for item in line.split(","):
                cleaned_url = item.strip()
                if cleaned_url:
                    urls.append(cleaned_url)

        if not urls:
            errors.append("Please enter at least one URL.")

        for raw_url in urls:
            valid_url, error = normalize_url(raw_url)

            if error:
                errors.append(f"{raw_url}: {error}")
                continue

            filename = generate_qr_code(valid_url, selected_format)

            new_record = {
                "url": valid_url,
                "format": selected_format,
                "filename": filename,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

            records.append(new_record)

        save_records(records)

    records = load_records()
    records = list(reversed(records))

    dashboard_stats = build_dashboard_stats(records)

    for record in records:
        record["image"] = url_for("static", filename=f"qrcodes/{record['filename']}")
        record["download"] = url_for("download_qr", filename=record["filename"])

    return render_template(
        "index.html",
        records=records,
        errors=errors,
        selected_format=selected_format,
        allowed_formats=ALLOWED_FORMATS,
        stats=dashboard_stats,
    )


@app.route("/download/<filename>")
def download_qr(filename):
    return send_from_directory(
        OUTPUT_DIR,
        filename,
        as_attachment=True
    )


@app.route("/clear", methods=["POST"])
def clear_qr_history():
    for file_path in OUTPUT_DIR.iterdir():
        if file_path.is_file() and file_path.name != ".gitkeep":
            file_path.unlink()

    save_records([])

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)