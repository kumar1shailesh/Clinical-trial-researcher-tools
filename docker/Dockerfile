FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt pyproject.toml ./
COPY src ./src
COPY configs ./configs
COPY data ./data

RUN pip install --upgrade pip && pip install . && pip install uvicorn

RUN useradd -u 10001 -m -s /sbin/nologin trials
USER trials

EXPOSE 8500
ENV HOST=0.0.0.0 PORT=8500 ALLOW_PHI=false
ENTRYPOINT ["trials-serve"]
