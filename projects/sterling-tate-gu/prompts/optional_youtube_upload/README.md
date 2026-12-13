# Optional YouTube uploader (not used for the current task)

The current task created Drive files and a copy-ready metadata TXT only. No YouTube Studio metadata change or video publish was performed.

The original workspace also contains an OAuth-based uploader. A copy of its Python utility and requirements is preserved here for reference. Use it only when the user explicitly asks for a YouTube upload. It requires a fresh, securely stored OAuth authorized-user JSON supplied through `YT_TOKEN_FILE`; never add that JSON, a refresh token, or environment secrets to this repository. The script checks a configured channel ID before uploading. Confirm target channel, visibility, schedule and title/description/tags before running it.
