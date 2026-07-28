# 일정 조율 에이전트 백엔드 (FastAPI) 이미지
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 프로젝트 메타/소스를 복사한 뒤 설치한다.
# (setuptools packages.find 가 app 패키지를 찾으려면 소스가 있어야 한다.)
COPY pyproject.toml ./
COPY app ./app
RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
