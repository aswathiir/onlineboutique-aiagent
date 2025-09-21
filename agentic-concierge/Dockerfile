FROM python:3.11-slim

WORKDIR /app

# System deps (ffmpeg for pydub audio handling)
RUN apt-get update && apt-get install -y \
    gcc \
    ffmpeg \
 && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# App code
COPY app.py ./

EXPOSE 8080
CMD ["python", "app.py"]
