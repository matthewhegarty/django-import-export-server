#!/usr/bin/env python3

"""
Upload a csv file.
Usage:

csv_upload.py host token filepath filename endpoint --dry-run
"""
import argparse

import requests


def do_upload(host, filepath, filename, endpoint="import", dry_run=False):
    content_type = "application/gzip" if filename.endswith(".gz") else "text/csv"
    _headers = {
        "Content-Disposition": f"attachment; filename={filename}",
        "Content-Type": content_type,
    }
    data = open(f"{filepath}/{filename}", "rb").read()
    url = f"{host}/v1/{endpoint}/"
    params = {}
    if dry_run:
        params["dry-run"] = 1
    res = requests.post(url, data=data, headers=_headers, params=params)
    if res.status_code == 202:
        print(f"OK: {res.status_code} {host}{res.headers['Location']}")
    else:
        print(f"failed: {res.status_code}: {str(res.content.decode())}")


def main():
    parser = argparse.ArgumentParser(description="Upload a file to a endpoint.")
    parser.add_argument("host", type=str, help="The host URL.")
    parser.add_argument(
        "filepath",
        type=str,
        help="The absolute path to the parent dir of the upload file.",
    )
    parser.add_argument("filename", type=str, help="The name of the upload file.")
    parser.add_argument(
        "--dry-run",
        dest="dry_run",
        action="store_true",
        help="Process the file in dry_run mode (default=False)",
    )

    args = parser.parse_args()

    do_upload(
        args.host,
        args.filepath,
        args.filename,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
