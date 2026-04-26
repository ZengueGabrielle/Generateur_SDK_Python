"""
main.py — Backend FastAPI du Keyce OpenAPI Generator
Expose les routes REST pour déclencher la génération de SDK.
"""
import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional
 
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
 
# Import de nos modules internes
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from generator.parser import OpenAPIParser
from generator.writer import SDKWriter
 
 
# ── Application FastAPI ─────────────────────────────────────
app = FastAPI(
    title="Keyce OpenAPI Generator API",
    description="API REST du générateur de SDK personnalisé Keyce.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
 
# Autoriser les requêtes depuis l'interface Tkinter ou tout autre client
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
 
OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
 
 
# ── Modèles Pydantic ────────────────────────────────────────
class GenerateRequest(BaseModel):
    spec_path: str
    output_dir: Optional[str] = None
 
class AnalyzeResponse(BaseModel):
    title: str
    version: str
    base_url: str
    endpoint_count: int
    schema_count: int
    endpoints: list
 
 
# ── Routes ──────────────────────────────────────────────────
@app.get("/", tags=["Info"])
def root():
    """Page d'accueil — vérifie que l'API est en ligne."""
    return {
        "message": "Keyce OpenAPI Generator est en ligne.",
        "docs": "/docs",
        "version": "1.0.0"
    }
 
 
@app.get("/health", tags=["Info"])
def health():
    """Health check — retourne OK si le serveur tourne."""
    return {"status": "ok"}
 
 
@app.post("/analyze", response_model=AnalyzeResponse, tags=["Génération"])
def analyze_spec(file: UploadFile = File(...)):
    """
    Analyse une spec OpenAPI 3.0 (YAML ou JSON) uploadée.
    Retourne les métadonnées sans générer de code.
    """
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
 
    try:
        parser = OpenAPIParser(tmp_path)
        parser.load()
        endpoints = parser.get_endpoints()
        return AnalyzeResponse(
            title=parser.get_title(),
            version=parser.get_version(),
            base_url=parser.get_base_url(),
            endpoint_count=len(endpoints),
            schema_count=len(parser.get_schemas()),
            endpoints=[{"method": e["method"], "path": e["path"],
                        "summary": e["summary"]} for e in endpoints],
        )
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.unlink(tmp_path)
 
 
@app.post("/generate", tags=["Génération"])
def generate_sdk(file: UploadFile = File(...), output_dir: str = Form(None)):
    """
    Génère un SDK Python complet à partir d'une spec OpenAPI uploadée.
    Retourne le fichier généré en téléchargement.
    """
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
 
    try:
        out_dir = output_dir or str(OUTPUT_DIR)
        parser = OpenAPIParser(tmp_path)
        parser.load()
        writer = SDKWriter(parser, out_dir)
        generated_path = writer.generate()
 
        return FileResponse(
            path=generated_path,
            media_type="text/x-python",
            filename=Path(generated_path).name,
        )
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne : {str(e)}")
    finally:
        os.unlink(tmp_path)
 
 
@app.post("/generate-from-path", tags=["Génération"])
def generate_from_path(request: GenerateRequest):
    """
    Génère un SDK à partir d'un chemin de fichier local.
    Utilisé par la commande PowerShell keyce-generate.
    """
    out_dir = request.output_dir or str(OUTPUT_DIR)
    try:
        parser = OpenAPIParser(request.spec_path)
        parser.load()
        writer = SDKWriter(parser, out_dir)
        generated_path = writer.generate()
        return {
            "success": True,
            "message": f"SDK généré avec succès.",
            "output_file": generated_path,
            "title": parser.get_title(),
            "endpoints": len(parser.get_endpoints()),
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur : {str(e)}")
