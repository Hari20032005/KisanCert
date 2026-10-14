# DRAFT Dockerfile (UNTESTED: the local Docker daemon (colima) was not running)
FROM python:3.12-slim-bookworm
# Debian bookworm's swi-prolog is 9.0.x; to match 10.0.x copy the runtime from the official image instead (see below).
RUN apt-get update && apt-get install -y --no-install-recommends swi-prolog-nox libgomp1 \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.lock.txt .
RUN pip install --no-cache-dir -r requirements.lock.txt
COPY . .
RUN python -m src.data.augment -n 5000 && python -m src.model.train
# pyswip 0.3.3 finds libswipl on Linux by running `swipl --dump-runtime-variables` (then ctypes find_library, then a few hard-coded
# x86_64 paths); if discovery fails set BOTH LIBSWIPL_PATH and SWI_HOME_DIR (it only short-circuits when both are set).
EXPOSE 8077
CMD ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8077"]
