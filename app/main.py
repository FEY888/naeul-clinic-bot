from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.routers import ask

# 실행 위치(로컬, Docker)와 상관없이 찾도록 이 파일 기준으로 경로를 만든다.
CHAT_PAGE_PATH = Path(__file__).parent / "static" / "index.html"

app = FastAPI()
app.include_router(ask.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def chat_page() -> FileResponse:
    return FileResponse(CHAT_PAGE_PATH)
