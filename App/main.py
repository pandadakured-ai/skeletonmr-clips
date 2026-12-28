
import subprocess
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

app = FastAPI(title="SkeletonMR Clips")

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


@app.get("/")
def home():
    return {"name": "SkeletonMR Clips", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/clips")
async def create_clip(
    video: UploadFile = File(...),
    start_seconds: float = Form(...),
    end_seconds: float = Form(...),
):
    if end_seconds <= start_seconds:
        raise HTTPException(400, "Invalid clip duration")

    if end_seconds - start_seconds > 180:
        raise HTTPException(400, "Maximum duration is 180 seconds")

    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / "source.mp4"
        output = OUTPUT_DIR / "clip.mp4"

        source.write_bytes(await video.read())

        command = [
            "ffmpeg", "-y",
            "-ss", str(start_seconds),
            "-i", str(source),
            "-t", str(end_seconds - start_seconds),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-c:a", "aac",
            "-movflags", "+faststart",
            str(output),
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=300,
            )
        except FileNotFoundError:
            raise HTTPException(500, "FFmpeg is not installed")

        if result.returncode != 0:
            raise HTTPException(500, result.stderr[-1000:])

    return FileResponse(
        output,
        media_type="video/mp4",
        filename="skeletonmr-clip.mp4",
    )
  
