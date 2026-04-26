"""
writer.py — Keyce OpenAPI Generator
Génère le code Python du SDK client à partir des données parsées.
"""
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
 
 
def _to_snake(name: str) -> str:
    """Convertit camelCase ou PascalCase en snake_case."""
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()
 
 
def _sanitize_fn(op_id: str) -> str:
    """Transforme un operationId en nom de fonction Python valide."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", op_id)
    return _to_snake(name)
 
 
class SDKWriter:
    """Génère le SDK Python client complet."""
 
    def __init__(self, parser, output_dir: str):
        self.parser = parser
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
 
    def generate(self) -> str:
        """Lance la génération complète. Retourne le chemin du fichier généré."""
        title = self.parser.get_title()
        class_name = re.sub(r"[^a-zA-Z0-9]", "", title) + "Client"
        base_url = self.parser.get_base_url()
        version = self.parser.get_version()
        endpoints = self.parser.get_endpoints()
        schemas = self.parser.get_schemas()
        security = self.parser.get_security_schemes()
 
        lines = []
        lines += self._header(title, version)
        lines += self._imports()
        lines += self._models(schemas)
        lines += self._client_class(class_name, base_url, security)
        for ep in endpoints:
            lines += self._method(ep)
        lines += [""]*2
        lines += self._footer(class_name, title)
 
        # Nom de fichier basé sur le titre
        safe_name = re.sub(r"[^a-z0-9_]", "_", title.lower())
        filename = self.output_dir / f"{safe_name}_client.py"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
 
        return str(filename)
 
    # ── sections ──────────────────────────────────────────
 
    def _header(self, title, version):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        return [
            '"""',
            f'SDK Python pour : {title}',
            f'Version API      : {version}',
            f'Généré par       : Keyce OpenAPI Generator',
            f'Date             : {ts}',
            f'',
            f'Usage :',
            f'    from {re.sub(chr(32), "_", title.lower())}_client import *',
            f'    client = {re.sub(chr(32),"",title)}Client()',
            '"""',
            "",
        ]
 
    def _imports(self):
        return [
            "import requests",
            "import json",
            "from typing import Optional, Dict, Any, List",
            "from dataclasses import dataclass, asdict",
            "",
            "# ── Exceptions ────────────────────────────────────────────",
            "",
            "class APIError(Exception):",
            "    \"\"\"Exception levée pour les erreurs HTTP de l'API.\"\"\"",
            "    def __init__(self, message: str, status_code: Optional[int] = None, response_body: Any = None):",
            "        super().__init__(message)",
            "        self.status_code = status_code",
            "        self.response_body = response_body",
            "",
        ]
 
    def _models(self, schemas: dict):
        if not schemas:
            return []
        lines = ["# ── Modèles de données (dataclasses) ──────────────────────", ""]
        for name, schema in schemas.items():
            lines.append("@dataclass")
            lines.append(f"class {name}:")
            props = schema.get("properties", {})
            required = schema.get("required", [])
            if not props:
                lines.append("    pass")
            else:
                for prop, prop_schema in props.items():
                    py_type = self._openapi_type(prop_schema)
                    if prop in required:
                        lines.append(f"    {prop}: {py_type}")
                    else:
                        lines.append(f"    {prop}: Optional[{py_type}] = None")
            lines.append("")
        lines.append("")
        return lines
 
    def _openapi_type(self, schema: dict) -> str:
        t = schema.get("type", "Any")
        mapping = {"string": "str", "integer": "int", "number": "float",
                   "boolean": "bool", "array": "list", "object": "dict"}
        return mapping.get(t, "Any")
 
    def _client_class(self, class_name, base_url, security):
        has_bearer = any(
            v.get("type") == "http" and v.get("scheme") == "bearer"
            for v in security.values()
        )
        has_apikey = any(v.get("type") == "apiKey" for v in security.values())
 
        lines = [
            "# ── Client principal ──────────────────────────────────────",
            "",
            f"class {class_name}:",
            f'    """Client HTTP généré pour accéder à l\'API. Généré par Keyce OpenAPI Generator."""',
            "",
        ]
 
        # __init__
        init_params = [f'        base_url: str = "{base_url}"', '        timeout: int = 30']
        if has_bearer:
            init_params.append("        token: Optional[str] = None")
        if has_apikey:
            init_params.append("        api_key: Optional[str] = None")
 
        lines.append("    def __init__(")
        lines.append("        self,")
        for p in init_params:
            lines.append(p + ",")
        lines.append("    ):")  
        lines.append("        self.base_url = base_url.rstrip('/')")
        lines.append("        self.timeout = timeout")
        lines.append("        self.session = requests.Session()")
        if has_bearer:
            lines += [
                "        if token:",
                "            self.session.headers.update({'Authorization': f'Bearer {token}'})",
            ]
        if has_apikey:
            lines += [
                "        if api_key:",
                "            self.session.headers.update({'X-API-Key': api_key})",
            ]
        lines.append("        self.session.headers.update({'Content-Type': 'application/json'})")
        lines.append("")
 
        # _request helper
        lines += [
            "    def _request(self, method: str, path: str, **kwargs) -> Any:",
            "        url = self.base_url + path",
            "        kwargs.setdefault('timeout', self.timeout)",
            "        response = self.session.request(method, url, **kwargs)",
            "        if not response.ok:",
            "            try:",
            "                body = response.json()",
            "            except Exception:",
            "                body = response.text",
            "            raise APIError(f\"Erreur HTTP {response.status_code} : {response.reason}\", response.status_code, body)",
            "        try:",
            "            return response.json()",
            "        except Exception:",
            "            return response.text",
            "",
        ]
        return lines
 
    def _get_ref_name(self, schema: dict) -> Optional[str]:
        if "$ref" in schema:
            return schema["$ref"].split("/")[-1]
        return None

    def _method(self, ep: dict):
        fn_name = _sanitize_fn(ep["operation_id"])
        method = ep["method"].upper()
        path = ep["path"]
        summary = ep.get("summary", "")
        params = ep.get("parameters", [])
        has_body = ep.get("request_body") is not None
 
        # Récupérer le type du body si présent
        body_type = "Dict[str, Any]"
        if has_body:
            try:
                body_schema = ep["request_body"]["content"]["application/json"]["schema"]
                ref = self._get_ref_name(body_schema)
                if ref:
                    body_type = ref
            except KeyError:
                pass

        # Récupérer le type de retour
        ret_type = "Any"
        item_type = None
        is_array = False
        responses = ep.get("responses", {})
        success_schema = {}
        for code in ["200", "201", "202"]:
            if str(code) in responses:
                try:
                    success_schema = responses[str(code)]["content"]["application/json"]["schema"]
                    break
                except KeyError:
                    pass

        if success_schema:
            if success_schema.get("type") == "array" and "items" in success_schema:
                item_type = self._get_ref_name(success_schema["items"])
                if item_type:
                    ret_type = f"List[{item_type}]"
                    is_array = True
            else:
                item_type = self._get_ref_name(success_schema)
                if item_type:
                    ret_type = item_type

        # Construire la signature
        sig_args = ["self"]
        path_params, query_params = [], []
        for param in params:
            pname = param.get("name", "param")
            pin   = param.get("in", "query")
            preq  = param.get("required", False)
            ptype = self._openapi_type(param.get("schema", {}))
            if pin == "path":
                path_params.append(pname)
                sig_args.append(f"{pname}: {ptype}")
            elif pin == "query":
                query_params.append(pname)
                if preq:
                    sig_args.append(f"{pname}: {ptype}")
                else:
                    sig_args.append(f"{pname}: Optional[{ptype}] = None")
 
        if has_body:
            sig_args.append(f"body: {body_type}")
 
        sig = ", ".join(sig_args)

        # Docstring enrichie
        doc_lines = [
            '        """',
            f'        {summary}' if summary else '        Appel généré.',
        ]
        if len(sig_args) > 1:
            doc_lines.append('')
            doc_lines.append('        Args:')
            for arg in sig_args[1:]:
                doc_lines.append(f'            {arg}')
        if ret_type != "Any":
            doc_lines.append('')
            doc_lines.append('        Returns:')
            doc_lines.append(f'            {ret_type}')
        doc_lines.append('        """')

        lines = [
            f"    def {fn_name}({sig}) -> {ret_type}:",
        ] + doc_lines
 
        # Construction du path avec f-string
        if path_params:
            formatted = path
            for pp in path_params:
                formatted = formatted.replace("{"+pp+"}", "{"+pp+"}")
            lines.append(f"        path = f\"{formatted}\"")
        else:
            lines.append(f"        path = \"{path}\"")
 
        # Params query
        if query_params:
            qdict = "{" + ", ".join([f'"{p}": {p}' for p in query_params]) + "}"
            lines.append(f"        params = {{k: v for k, v in {qdict}.items() if v is not None}}")
            if has_body:
                lines.append(f"        data = self._request('{method}', path, params=params, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)")
            else:
                lines.append(f"        data = self._request('{method}', path, params=params)")
        elif has_body:
            lines.append(f"        data = self._request('{method}', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)")
        else:
            lines.append(f"        data = self._request('{method}', path)")

        # Désérialisation
        if item_type:
            if is_array:
                lines.append(f"        return [{item_type}(**item) for item in data] if isinstance(data, list) else data")
            else:
                lines.append(f"        return {item_type}(**data) if isinstance(data, dict) else data")
        else:
            lines.append(f"        return data")
 
        lines.append("")
        return lines
 
    def _footer(self, class_name, title):
        return [
            "# ── Exemple d'utilisation rapide ──────────────────────────",
            "# if __name__ == '__main__':",
            f"#     client = {class_name}()",
            "#     print(client)  # Remplace par un vrai appel",
        ]