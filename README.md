# Doc IA Pipeline (CPU-only) - Cámara de Comercio & RUT (DIAN)

## Requisitos
- Docker y Docker Compose instalados.

## Estructura
- data/train/CERT_CAMARA/  -> ponga aquí PDFs de cámara
- data/train/RUT_DIAN/     -> ponga aquí PDFs de RUT
- data/models/             -> se guarda el modelo entrenado

## Build & Run
docker compose up -d --build

## Entrenar
docker exec -it doc-ia python scripts/train.py

## Probar clasificación
curl -F "file=@/ruta/certificado_camara.pdf" -F "abstain_thr=0.85" http://localhost:8000/classify
curl -F "file=@/ruta/rut.pdf"                -F "abstain_thr=0.85" http://localhost:8000/classify

## Probar extracción (clase conocida)
curl -F "file=@/ruta/certificado_camara.pdf" -F "doc_class=CERT_CAMARA" http://localhost:8000/extract
curl -F "file=@/ruta/rut.pdf"                -F "doc_class=RUT_DIAN"    http://localhost:8000/extract

## Probar todo-en-uno
curl -F "file=@/ruta/certificado_camara.pdf" http://localhost:8000/classify_extract
curl -F "file=@/ruta/rut.pdf"                http://localhost:8000/classify_extract

## Notas
- CPU-only: sin dependencias GPU.
- OCR selectivo: intenta texto embebido; si no, primeras páginas; luego completo.
- Ajuste de umbral de abstención: ABSTAIN_THR (env) o form field.

## Verificación
- Tras `docker compose up -d --build`, el contenedor `doc-ia` expone http://localhost:8000/docs
- `docker exec -it doc-ia python scripts/train.py` entrena y guarda `/app/data/models/classifier.joblib`
- Los curl devuelven JSON con prediction y/o metadata
