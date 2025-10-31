import re
from typing import Dict


PATTERNS_COMMON = {
    "NIT": [
        re.compile(r"\bNIT[:\s]*([0-9]{7,10}-\d)\b", re.I),
        re.compile(r"\b([0-9]{7,10}-\d)\b"),
    ],
    "RAZON_SOCIAL": [
        re.compile(r"(?:RAZ[ÓO]N\s+SOCIAL|NOMBRE\s+O\s+RAZ[ÓO]N\s+SOCIAL)[:\s]+(.+)", re.I),
    ],
    "FECHA": [
        re.compile(r"\b(\d{2}[\/-]\d{2}[\/-]\d{4})\b"),
        re.compile(r"\b(\d{4}[\/-]\d{2}[\/-]\d{2})\b"),
    ],
    "DIRECCION": [
        re.compile(r"(?:DIRECCI[ÓO]N)[:\s]+(.+)", re.I),
    ],
}

CAMARA_SPEC = {
    "MATRICULA": [
        re.compile(r"(?:MATR[ÍI]CULA\s+MERCANTIL|N[°º]\s*MATR[ÍI]CULA)[:\s]*([A-Z0-9\-\./]+)", re.I),
    ],
    "CAMARA": [
        re.compile(r"C[ÁA]MARA\s+DE\s+COMERCIO\s+DE\s+([A-ZÁÉÍÓÚÑ\s]+)", re.I),
    ],
    "CIUDAD": [
        re.compile(r"(?:DOMICILIO|CIUDAD)[:\s]+([A-ZÁÉÍÓÚÑ\s]+)", re.I),
    ],
    "REPRESENTANTE_LEGAL": [
        re.compile(r"(?:REPRESENTANTE\s+LEGAL)[:\s]+(.+)", re.I),
    ],
    "TIPO_PERSONA": [
        re.compile(r"(?:TIPO\s+DE\s+PERSONA)[:\s]+(NATURAL|JUR[ÍI]DICA)", re.I),
    ],
    "ESTADO_MATRICULA": [
        re.compile(r"(?:ESTADO\s+DE\s+LA\s+MATR[ÍI]CULA)[:\s]+(.+)", re.I),
    ],
    "CIIU": [
        re.compile(r"(?:C[ÓO]DIGO\s+CIIU|CIIU)[:\s]*([A-Z0-9\-.]+)", re.I),
    ],
    "ACTIVIDAD_ECONOMICA": [
        re.compile(r"(?:ACTIVIDAD\s+ECON[ÓO]MICA)[:\s]+(.+)", re.I),
    ],
}

RUT_SPEC = {
    "NUM_IDENTIFICACION": [
        re.compile(r"(?:N[ÚU]MERO\s+DE\s+IDENTIFICACI[ÓO]N|IDENTIFICACI[ÓO]N)[:\s]*([0-9.]+-?\d?)", re.I),
    ],
    "DV": [
        re.compile(r"(?:D[ÍI]GITO\s+DE\s+VERIFICACI[ÓO]N|DV)[:\s]*([0-9])", re.I),
    ],
    "NOMBRE_COMERCIAL": [
        re.compile(r"(?:NOMBRE\s+COMERCIAL)[:\s]+(.+)", re.I),
    ],
    "RESPONSABILIDADES": [
        re.compile(r"(?:RESPONSABILIDADES\s+FISCALES?)[:\s]+(.+)", re.I),
    ],
    "REGIMEN": [
        re.compile(r"(?:R[ÉE]GIMEN)[:\s]+(.+)", re.I),
    ],
    "OBLIGACIONES": [
        re.compile(r"(?:OBLIGACIONES)[:\s]+(.+)", re.I),
    ],
    "FECHA_INSCRIPCION": [
        re.compile(r"(?:FECHA\s+DE\s+INSCRIPCI[ÓO]N)[:\s]+([\d/\-]+)", re.I),
    ],
    "FECHA_ACTUALIZACION": [
        re.compile(r"(?:FECHA\s+DE\s+[ÚU]LTIMA\s+ACTUALIZACI[ÓO]N)[:\s]+([\d/\-]+)", re.I),
    ],
}


def first_match(text, patterns):
    for p in patterns:
        m = p.search(text or "")
        if m:
            return m.group(1).strip() if m.groups() else m.group(0).strip()
    return None


def extract_metadata(text: str, doc_class: str) -> Dict:
    out = {}
    for k, pats in PATTERNS_COMMON.items():
        out[k] = first_match(text, pats)

    doc_class = (doc_class or "").upper().strip()
    if doc_class == "CERT_CAMARA":
        for k, pats in CAMARA_SPEC.items():
            out[k] = first_match(text, pats)
        total_fields = len(PATTERNS_COMMON) + len(CAMARA_SPEC)
    elif doc_class == "RUT_DIAN":
        for k, pats in RUT_SPEC.items():
            out[k] = first_match(text, pats)
        total_fields = len(PATTERNS_COMMON) + len(RUT_SPEC)
    else:
        total_fields = len(PATTERNS_COMMON)

    ok = sum(1 for v in out.values() if v)
    out["_confidence_extraction"] = ok / max(total_fields, 1)
    out["_status"] = "OK" if out["_confidence_extraction"] >= 0.5 else "REVISAR_MANUAL"
    out["_doc_class"] = doc_class
    return out
