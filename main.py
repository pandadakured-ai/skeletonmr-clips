from pathlib import Path
import shutil
import subprocess
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

BASE = Path(__file__).resolve().parent.parent
UPLOADS = BASE / "uploads"
OUTPUTS = BASE / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(
    title="SkeletonMR Clips",
    description="Rights-conscious starter API for producing vertical video clips.",
    version="0.1.0",
)

def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None

@app.get("/health")
def health():
    return {"status": "ok", "ffmpeg_available": ffmpeg_available(),
            "publishing_enabled": False}

@app.post("/clips")
async def create_clip(
    video: UploadFile = File(...),
    start_seconds: float = Form(..., gt=0),
    end_seconds: float = Form(..., gt=0),
    subtitle_file: UploadFile | None = File(default=None),
):
    if not ffmpeg_available():
        raise HTTPException(503, "FFmpeg is not installed on this host.")
    if end_seconds <= start_seconds:
        raise HTTPException(400, "end_seconds must be greater than start_seconds.")
    if end_seconds - start_seconds > 180:
        raise HTTPException(400, "Starter limit is 180 seconds per clip.")
    suffix = Path(video.filename or "source.mp4").suffix or ".mp4"
    job_id = uuid.uuid4().hex
    source_path = UPLOADS / f"{job_id}{suffix}"
    output_path = OUTPUTS / f"{job_id}.mp4"
    subtitle_path = None

    try:
        with source_path.open("wb") as target:
            shutil.copyfileobj(video.file, target)

        command = [
            "ffmpeg", "-y", "-ss", str(start_seconds), "-i", str(source_path),
            "-t", str(end_seconds - start_seconds),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        ]

        if subtitle_file and subtitle_file.filename:
            subtitle_path = UPLOADS / f"{job_id}.srt"
            with subtitle_path.open("wb") as target:
                shutil.copyfileobj(subtitle_file.file, target)
            # Escape the path for FFmpeg's subtitles filter.
            escaped = str(subtitle_path).replace("\\", "\\\\").replace(":", "\\:")
            command[command.index("-vf") + 1] += f",subtitles='{escaped}'"

        command.append(str(output_path))
        result = subprocess.run(command, capture_output=True, text=True, timeout=900)
        if result.returncode != 0 or not output_path.exists():
            detail = (result.stderr or "FFmpeg failed")[-1800:]
            raise HTTPException(500, detail)

        return {
            "job_id": job_id,
            "status": "completed",
            "download_url": f"/clips/{job_id}/download",
            "note": "Review rights, context, crop, and captions before publishing."
        }
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "FFmpeg timed out.")
    finally:
        source_path.unlink(missing_ok=True)
        if subtitle_path:
            subtitle_path.unlink(missing_ok=True)

@app.get("/clips/{job_id}/download")
def download_clip(job_id: str):
    path = OUTPUTS / f"{job_id}.mp4"
    if not path.exists():
        raise HTTPException(404, "Clip not found or already removed.")
    return FileResponse(path, media_type="video/mp4", filename=f"skeletonmr-{job_id}.mp4")
