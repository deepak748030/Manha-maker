# Runbook: single-file >100 MB upload to Google Drive (no compress, no split)

**Goal:** deliver a master that is larger than the `upload_file` cap (100 MB) to
Google Drive as **one single MP4 file** — without compressing, re-encoding, or
splitting it into separate video files. The transfer moves in chunks; the Drive
deliverable is the one original file.

**Helper:** `tools/resumable_upload_chunks.py` (implements everything below).

## Why not the normal tools

| Path | Limit |
|---|---|
| `upload_file` connector tool | Arena refuses files > 100 MB per call |
| byte-split / time-split chunks | creates multiple video files — user rule forbids it |
| compress / re-encode | degrades the master — user rule forbids it |
| `initiate_resumable_upload` + chunk PUT | **no size cap**, one final file — this runbook |

## Hard prerequisite: sandbox egress

Chunk streaming is a direct `HTTPS PUT` from the session's sandbox to
`https://www.googleapis.com/upload/...`. **Always probe before promising anything:**

```bash
curl -s -m 5 -o /dev/null -w '%{http_code}\n' https://www.googleapis.com
```

A non-`000` answer (e.g. `000`/timeout/SSL reset = blocked) means the sandbox
cannot reach Google's upload hosts and this method will NOT work there. In that
case **stop and say so** — never fall back to compress/split silently, and never
claim an upload completed when it did not.

Verification status (keep this table honest and append-only):

| Date | Environment | Result |
|---|---|---|
| 2026-12-13 | restricted-egress agent sandbox (github/pypi-only egress) | `initiate_resumable_upload` OK (connector side); chunk PUT **blocked** — TLS to `www.googleapis.com` killed at firewall (`SSLZeroReturnError`). Method NOT usable there; nothing uploaded, nothing claimed. |

So far the method is documented and scripted but **not yet verified end-to-end**;
it follows Google's documented resumable-upload protocol exactly as the
connector's `initiate_resumable_upload` docstring specifies. The first session
that passes the egress probe should run it against a >100 MB master and append
the result to the table.

## Procedure

1. **Have the single original file in the workspace.** Know its exact size in
   bytes (and ideally its SHA-256). Example of record for Chapter 1:
   `chapter01_hindi_v1.mp4`, 109,768,069 bytes,
   sha256 `132fdc232fb6d255fffe2302237538d29ac19cf85bfe024e12993752d9f3c871`
   (`quality/chapter01_QA.json`).
2. **Probe egress** (above). Blocked → stop and report.
3. **Initiate the session** with the google_drive connector tool
   `initiate_resumable_upload`: pass `file_name`, `mime_type` (`video/mp4`),
   `parent_id` (target folder), and the **exact** `file_size` in bytes.
   The response carries `session_uri` (valid 7 days) and `expires_at`.
4. **Never show the session URI in chat.** Write it to a temp file outside the
   repo (e.g. `/tmp/resumable_session.txt`) and pass `--session-file`; the
   helper redacts it from every error it prints. Never commit it anywhere.
5. **Stream the file** (256 KiB chunks, only the final chunk may be smaller):

   ```bash
   python tools/resumable_upload_chunks.py \
       --file outputs/final/chapter01_hindi_v1.mp4 \
       --session-file /tmp/resumable_session.txt \
       --expected-size 109768069
   ```

   Optional first step in a new environment: `--probe-only` sends one chunk and
   reports `X-Goog-Upload-Status: active` without finalizing.
6. **Protocol the helper speaks** (also usable by hand with `curl`):

   | Header | Value |
   |---|---|
   | `X-Goog-Upload-Command` | `upload` per chunk; `upload/finalize` on the final chunk; `query` to read the committed offset (resume) |
   | `X-Goog-Upload-Offset` | absolute byte offset of this chunk |
   | `X-Goog-Upload-Total-Size` | total file size in bytes (every request) |
   | `Content-Type` | `application/octet-stream` |

   Response header `X-Goog-Upload-Status` is the source of truth: `active` =
   keep sending; `final` = done. **Branch on this header, not on HTTP status.**
   On interruption, re-run the helper — it queries the committed offset and
   resumes there.
7. **Finalize** returns the Drive file resource. Verify with `get_file`:
   `size` must equal the local byte count (109,768,069 for the example above),
   then give the `webViewLink`. An upload without a verified size is not done.

## Rebuilding the single file if only the delivered chunks exist

If the original master is lost but the two chunk files from the 2026-12-13
Drive delivery are at hand, rebuild the single MP4 losslessly (video stream is
bit-identical; only the audio seam carries one extra AAC generation):

```bash
printf "file '%s'\nfile '%s'\n" chapter01_hindi_v1_chunk1of2.mp4 chapter01_hindi_v1_chunk2of2.mp4 > /tmp/list.txt
ffmpeg -f concat -safe 0 -i /tmp/list.txt -c copy chapter01_hindi_v1.mp4
```

(Those chunks live in the Drive folder "Richest Man: Divine-Grade Reconstruct
System", ids `1sy09o3NjkJF0-BBG3f8DERzitYFLDlF7` and
`1gELpUAfMji-bXf-0BoW4n6TKzIeLB7Bo`.)

## Security checklist

- [ ] Session URI never printed in chat, commits, or logs (helper redacts; check its output before sharing)
- [ ] Session file kept in /tmp (or equivalent), deleted after the transfer
- [ ] No credentials or OAuth material in the repository (see root `AGENTS.md` → Data safety)
- [ ] Upload claimed complete only after `X-Goog-Upload-Status: final` **and** a Drive-side size check
