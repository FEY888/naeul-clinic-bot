FROM python:3.15-slim

# uv 공식 이미지에서 uv 실행 파일만 가져온다. 버전을 고정해야 빌드할 때마다 결과가 같다.
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

WORKDIR /app

# 서버에는 pytest, ruff 같은 개발용 패키지가 필요 없다.
ENV UV_NO_DEV=1
ENV UV_COMPILE_BYTECODE=1

COPY . /app
RUN uv sync --locked

ENV PATH="/app/.venv/bin:$PATH"

CMD ["fastapi", "run", "app/main.py", "--port", "8000"]