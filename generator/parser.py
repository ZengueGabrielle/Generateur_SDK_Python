"""
parser.py — Keyce OpenAPI Generator
Lit une spec OpenAPI 3.0 (YAML ou JSON) et retourne un dict normalisé.
"""
import json
import yaml
from pathlib import Path
 
 
class OpenAPIParser:
    """Parse et valide une spécification OpenAPI 3.0."""
 
    def __init__(self, spec_path: str):
        self.spec_path = Path(spec_path)
        self.spec: dict = {}
 
    def load(self) -> dict:
        """Charge le fichier YAML ou JSON et retourne le dict brut."""
        if not self.spec_path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {self.spec_path}")
 
        suffix = self.spec_path.suffix.lower()
        with open(self.spec_path, "r", encoding="utf-8") as f:
            if suffix in (".yaml", ".yml"):
                self.spec = yaml.safe_load(f)
            elif suffix == ".json":
                self.spec = json.load(f)
            else:
                raise ValueError(f"Format non supporté : {suffix}. Utilise .yaml ou .json")
 
        self._validate()
        return self.spec
 
    def _validate(self):
        """Vérifie les champs obligatoires d'une spec OpenAPI 3.0."""
        if "openapi" not in self.spec:
            raise ValueError("Champ 'openapi' manquant dans la spec.")
        version = str(self.spec["openapi"])
        if not version.startswith("3."):
            raise ValueError(f"Version {version} non supportée. Seul OpenAPI 3.x est pris en charge.")
        if "info" not in self.spec:
            raise ValueError("Champ 'info' manquant dans la spec.")
        if "paths" not in self.spec:
            raise ValueError("Champ 'paths' manquant dans la spec.")
 
    def get_title(self) -> str:
        """Retourne le titre de l'API."""
        return self.spec.get("info", {}).get("title", "UnknownAPI")
 
    def get_version(self) -> str:
        """Retourne la version de l'API."""
        return self.spec.get("info", {}).get("version", "1.0.0")
 
    def get_base_url(self) -> str:
        """Retourne l'URL de base du premier serveur déclaré."""
        servers = self.spec.get("servers", [])
        if servers:
            return servers[0].get("url", "http://localhost:8000")
        return "http://localhost:8000"
 
    def get_endpoints(self) -> list:
        """
        Retourne une liste de dicts représentant chaque opération.
        Chaque dict contient : path, method, operation_id, summary,
        parameters, request_body, responses.
        """
        endpoints = []
        paths = self.spec.get("paths", {})
 
        for path, path_item in paths.items():
            for method in ["get", "post", "put", "delete", "patch", "options", "head"]:
                operation = path_item.get(method)
                if operation is None:
                    continue
 
                # Construire l'operation_id si absent
                op_id = operation.get("operationId")
                if not op_id:
                    # Générer un nom à partir du path et méthode
                    clean = path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
                    op_id = f"{method}_{clean}" if clean else method
 
                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "operation_id": op_id,
                    "summary": operation.get("summary", ""),
                    "description": operation.get("description", ""),
                    "parameters": operation.get("parameters", []),
                    "request_body": operation.get("requestBody"),
                    "responses": operation.get("responses", {}),
                    "tags": operation.get("tags", ["default"]),
                })
 
        return endpoints
 
    def get_schemas(self) -> dict:
        """Retourne les schémas définis dans components/schemas."""
        return self.spec.get("components", {}).get("schemas", {})
 
    def get_security_schemes(self) -> dict:
        """Retourne les schemes de sécurité."""
        return self.spec.get("components", {}).get("securitySchemes", {})

