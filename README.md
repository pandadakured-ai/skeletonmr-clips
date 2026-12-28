# SkeletonMR Clips — starter

A free-first starter for creating vertical clips from videos you own or are explicitly licensed to use.

## What this starter does
- Accepts a local source video and a start/end time.
- Uses FFmpeg to cut a segment and render a 9:16 vertical MP4.
- Adds optional SRT subtitles when supplied.
- Keeps YouTube publishing disabled by default.

This is a practical first milestone, not a fully autonomous clipping service. Automatic highlight detection, transcription, campaign discovery, cloud scheduling, and YouTube OAuth are not included yet.

## Requirements
- Python 3.11+
- FFmpeg installed and available on PATH

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000/docs`.

## Create a clip
`POST /clips` as multipart form data:
- `video`: source video file
- `start_seconds`: clip start
- `end_seconds`: clip end
- `subtitle_file`: optional SRT file

The output is stored in `outputs/`. Only upload material you own, have licensed, or are otherwise permitted to use.

## Safety and cost rules
- No paid service is configured or required by this starter.
- Never commit API keys, OAuth tokens, cookies, or passwords.
- Publishing is intentionally not implemented until channel-owner OAuth and rights checks are completed.
- Free hosting has quotas, sleep limits, and storage limits; do not assume 24/7 execution.
- Add original commentary/context and meaningful editing where appropriate. Permission to use a clip does not guarantee YouTube monetization eligibility.

## Next milestones
1. Add transcription and timestamped transcript storage.
2. Add human-reviewed highlight candidates.
3. Add caption generation and safe-area checks.
4. Add a queue and cloud worker after confirming a genuinely free hosting option.
5. Add YouTube upload only after secure OAuth authorization and a final rights review.
