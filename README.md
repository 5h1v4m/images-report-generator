# Image Report Generator

A tiny Python tool that scans a folder (non-recursive) for image files and produces:

* `image_report.txt` – one line per image:
  `file_name_without_ext - WIDTHxHEIGHT - SIZE_IN_BYTES bytes`
* `image_report.html` – a clean, responsive gallery with thumbnails and details.
  Non-square images are highlighted with a light red card background and a “not square” chip.
  Thumbnails are saved under `image_report_assets/thumbs/`.

## Features

* Non-recursive scan of a single folder (by design).
* Supports common formats: JPG/JPEG, PNG, BMP, GIF, TIFF, WEBP, JFIF, and (optionally) HEIC/HEIF.
* Fast, lightweight thumbnails (max 240px) for quick HTML loading.
* Skipped files (unreadable/unsupported) are listed at the end of both reports.

## Requirements

* Python 3.8+
* [Pillow](https://pypi.org/project/Pillow/) for image I/O

  ```bash
  pip install Pillow
  ```
* (Optional) HEIC/HEIF support:

  ```bash
  pip install pillow-heif
  ```

## Usage

```bash
python image_report.py "C:\absolute\path\to\folder"
# or
python image_report.py /absolute/path/to/folder
```

**Outputs (written to the same folder):**

* `image_report.txt`
* `image_report.html`
* `image_report_assets/thumbs/` (generated thumbnails)

## Output Format (text)

Example line:

```
my_photo - 4032x3024 - 2,345,678 bytes
```

## HTML Report

* Responsive grid (1–3 columns depending on viewport).
* Lazy-loaded thumbnails for performance.
* Non-square images are visually flagged (light red background + “not square” chip).
* A summary header shows total images and count of non-square ones.

## Notes & Tips

* The scan is **non-recursive**. If you want recursion later, it can be added easily.
* HEIC/HEIF preview requires `pillow-heif`. Without it, those files may be listed as skipped.
* File size shown is the filesystem size in bytes (not encoded pixel data size).
* Very large or corrupted images will be skipped with a reason.

## Troubleshooting

* **“Cannot identify image file”**: install `pillow-heif` for HEIC/HEIF or verify the file isn’t corrupted.
* **Permission errors**: ensure you have read/write access to the target folder.
* **Antivirus flags**: the script just reads images and writes reports; whitelist if necessary.


## Acknowledgments

Built with ❤️ and Pillow.
