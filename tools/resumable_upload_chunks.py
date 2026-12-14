#!/usr/bin/env python3
"""Stream a local file into a Google Drive resumable upload session in 256 KiB chunks.

Purpose: deliver a master LARGER than the 100 MB `upload_file` cap as ONE single
file on Drive — no compression, no re-encode, no split into separate video files.
The transfer moves in chunks, but the Drive deliverable is the one original file.

Protocol (as documented by the google_drive connector's initiate_resumable_upload):
  - PUT chunks to the session URI with headers:
      X-Goog-Upload-Command:      upload        (every non-final chunk)
                                  upload/finalize (the final, possibly smaller, chunk)
                                  query         (read committed offset for resume)
      X-Goog-Upload-Offset:       absolute byte offset of this chunk
      X-Goog-Upload-Total-Size:   total file size in bytes (every request)
      Content-Type:               application/octet-stream
  - Chunk size is 256 KiB (262144 bytes); only the final chunk may be smaller.
  - Branch on the X-Goog-Upload-Status response header (active/final) — NOT on
    the HTTP status code.
  - The finalize response body carries the Drive file resource (id, name, size).

Security rules (also in tools/RESUMABLE_UPLOAD_RUNBOOK.md):
  - The session URI is a credential: never print it in chat, logs, or the repo.
    This script takes it from --session-file (preferred) or the
    RESUMABLE_SESSION_URI env var and redacts it from any error it prints.
  - Sessions are pre-authorized and expire (7 days). Do not commit them.

Usage:
    python tools/resumable_upload_chunks.py --file path/to/master.mp4 \
        --session-file /tmp/resumable_session.txt [--probe-only]

    --probe-only  sends ONE chunk and reports X-Goog-Upload-Status, then stops
                  (egress + mechanics test before any long transfer; nothing is
                  finalized, so no file appears on Drive).

Exit code 0 = finalized (or probe accepted); non-zero = stopped with the byte
offset safe to resume from.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    raise SystemExit("requests is required (pip install requests; see requirements.txt)")

CHUNK = 256 * 1024  # 256 KiB, as documented


def redact(text: str, uri: str) -> str:
    """Strip every trace of the session URI (a credential) from printed errors.

    requests exceptions print host and url separately, so replacing the full URI
    is not enough: also neutralise the upload_id / session_crd query parameters
    and the host+path tail.
    """
    if not uri:
        return text
    out = text.replace(uri, "[session-uri]")
    if "://" in uri:
        out = out.replace(uri.split("://", 1)[1], "[session-uri-host+path]")
    out = re.sub(r"upload_id=[^&\s'\"]+", "upload_id=[redacted]", out)
    out = re.sub(r"session_crd=[^&\s'\"]+", "session_crd=[redacted]", out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", required=True, help="local file to stream (may be larger than 100 MB)")
    ap.add_argument("--session-file", help="file containing the resumable session URI (preferred; never commit it)")
    ap.add_argument("--chunk-size", type=int, default=CHUNK, help="chunk size in bytes (default 262144 = 256 KiB)")
    ap.add_argument("--expected-size", type=int, help="refuse to start unless the file size matches (guards the declared total size)")
    ap.add_argument("--probe-only", action="store_true", help="send only the first chunk to prove egress + mechanics; do not finalize")
    args = ap.parse_args()

    uri = ""
    if args.session_file:
        uri = Path(args.session_file).read_text(encoding="utf-8").strip()
    if not uri:
        uri = os.environ.get("RESUMABLE_SESSION_URI", "").strip()
    if not uri:
        raise SystemExit("no session URI: pass --session-file or set RESUMABLE_SESSION_URI")
    if not uri.startswith("https://"):
        raise SystemExit("session URI must be https")

    path = Path(args.file)
    if not path.is_file():
        raise SystemExit("file not found: {}".format(path))
    size = path.stat().st_size
    if args.expected_size is not None and size != args.expected_size:
        raise SystemExit("size mismatch: file is {} bytes, --expected-size {} (re-initiate the session with the true size)".format(size, args.expected_size))
    if size == 0:
        raise SystemExit("refusing empty file")

    # Resume support: ask the session how many bytes are already committed.
    offset = 0
    try:
        r = requests.put(uri, headers={"X-Goog-Upload-Command": "query",
                                       "X-Goog-Upload-Total-Size": str(size)}, timeout=60)
        st = r.headers.get("X-Goog-Upload-Status", "")
        off = r.headers.get("X-Goog-Upload-Offset", "0")
        if st:
            print("query: status={} committed_offset={}".format(st, off))
        if st == "final":
            print("session already finalized; nothing to do")
            return
        if st == "active" and str(off).isdigit():
            offset = int(off)
    except requests.RequestException as e:
        print("query not supported/failed (continuing from offset 0): {}".format(redact(str(e), uri)))

    with open(path, "rb") as f:
        f.seek(offset)
        while offset < size:
            chunk = f.read(args.chunk_size)
            if not chunk:
                break
            last = offset + len(chunk) >= size
            cmd = "upload/finalize" if last else "upload"
            try:
                r = requests.put(uri, data=chunk, timeout=600, headers={
                    "X-Goog-Upload-Command": cmd,
                    "X-Goog-Upload-Offset": str(offset),
                    "X-Goog-Upload-Total-Size": str(size),
                    "Content-Type": "application/octet-stream",
                })
            except requests.RequestException as e:
                sys.exit("chunk PUT failed at offset {} (safe to resume): {}".format(offset, redact(str(e), uri)))
            st = r.headers.get("X-Goog-Upload-Status", "")
            new_off = r.headers.get("X-Goog-Upload-Offset", "")
            print("offset={} bytes={} command={} status={}".format(offset, len(chunk), cmd, st or "(none)"))
            if st == "final":
                try:
                    meta = r.json()
                except ValueError:
                    meta = {}
                print("UPLOAD FINAL: id={} name={} size={}".format(meta.get("id"), meta.get("name"), meta.get("size", size)))
                return
            if st != "active":
                sys.exit("unexpected X-Goog-Upload-Status {!r} at offset {} — branch on active/final, not the HTTP status".format(st, offset))
            offset = int(new_off) if str(new_off).isdigit() else offset + len(chunk)
            if args.probe_only:
                print("PROBE OK: session accepted a {}-byte chunk (status=active). Egress + mechanics verified; NOT finalizing.".format(len(chunk)))
                return
    raise SystemExit("stream ended before finalize — resume from offset {}".format(offset))


if __name__ == "__main__":
    main()
