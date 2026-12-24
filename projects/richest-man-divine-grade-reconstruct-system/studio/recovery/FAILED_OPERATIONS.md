# FAILED_OPERATIONS.md (updated 2026-12-24)
| When | Operation | Failure | Resolution |
|---|---|---|---|
| 2026-12-16 | git push x3 | gnutls_handshake TLS fail; curl github.com=000 (egress down) | retried next turn (github:200); commits were safe locally |
| 2026-12-16 | 10x generate_image v4 retakes (s05-s08c) | generated OK but staged only in /tmp; turn-boundary reset wiped them | LOST — regenerate needed under new production; prevention: commit every turn |
| 2026-12-16 | read_file_text on master doc | result truncated mid (20k cap) | download_file saved FULL doc to workspace -> read_file complete |
| 2026-12-16 | bash cp /tmp/v4_keep | No such file (reset wiped /tmp) | see row 2 |
