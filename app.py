import os, tempfile, shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from faster_whisper import WhisperModel
from deep_translator import GoogleTranslator

APP_DIR = Path(__file__).parent
UPLOAD_DIR = APP_DIR / "uploads"
OUTPUT_DIR = APP_DIR / "outputs"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Video Translator 中文→Tiếng Việt")
_model = None

def get_model():
    global _model
    if _model is None:
        # First run downloads the small multilingual model (~ size varies).
        _model = WhisperModel(os.getenv("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    return _model

def stamp(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

@app.get("/", response_class=HTMLResponse)
def home():
    return (APP_DIR / "index.html").read_text(encoding="utf-8")

@app.post("/api/translate")
async def translate_video(video: UploadFile = File(...), source_language: str = Form("zh-CN")):
    allowed = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
    suffix = Path(video.filename or "video.mp4").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, "Định dạng video chưa được hỗ trợ.")
    safe_name = Path(video.filename).name
    temp_path = UPLOAD_DIR / f"input{suffix}"
    try:
        with temp_path.open("wb") as f:
            shutil.copyfileobj(video.file, f)
        model = get_model()
        segments, info = model.transcribe(str(temp_path), language="zh", vad_filter=True, beam_size=5)
        translator = GoogleTranslator(source="zh-CN", target="vi")
        lines = []
        preview = []
        for idx, seg in enumerate(segments, 1):
            original = (seg.text or "").strip()
            if not original:
                continue
            try:
                vietnamese = translator.translate(original) or original
            except Exception:
                vietnamese = original
            lines.extend([str(len(preview) + 1), f"{stamp(seg.start)} --> {stamp(seg.end)}", vietnamese, ""])
            preview.append({"start": stamp(seg.start), "end": stamp(seg.end), "zh": original, "vi": vietnamese})
        if not preview:
            raise HTTPException(422, "Không nhận diện được lời thoại trong video.")
        out_name = "phu_de_tieng_viet.srt"
        out_path = OUTPUT_DIR / out_name
        out_path.write_text("\n".join(lines), encoding="utf-8-sig")
        return {"filename": out_name, "download_url": "/api/download", "segments": preview,
                "detected_language": info.language, "count": len(preview)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Không xử lý được video: {e}")
    finally:
        try:
            temp_path.unlink(missing_ok=True)
        except Exception:
            pass

@app.get("/api/download")
def download_srt():
    path = OUTPUT_DIR / "phu_de_tieng_viet.srt"
    if not path.exists():
        raise HTTPException(404, "Bạn chưa tạo phụ đề.")
    return FileResponse(path, filename="phu_de_tieng_viet.srt", media_type="application/x-subrip")
