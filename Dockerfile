FROM python:3.11-slim

ENV PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1

# System deps: Tesseract (Spanish), OpenCV runtime libs, Ghostscript for camelot
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       tesseract-ocr \
       tesseract-ocr-spa \
       tessdata-fast \
       poppler-utils \
       libgl1 \
       libglib2.0-0 \
       ghostscript \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY scripts ./scripts
COPY data ./data

EXPOSE 8000
CMD ["uvicorn", "src.app:api", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
