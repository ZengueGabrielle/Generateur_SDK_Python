"""
SDK Python pour : PetStore API
Version API      : 1.0.0
Généré par       : Keyce OpenAPI Generator
Date             : 2026-04-27 14:17

Usage :
    from petstore_api_client import *
    client = PetStoreAPIClient()
"""

import requests
import json
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict

# ── Exceptions ────────────────────────────────────────────

class APIError(Exception):
    """Exception levée pour les erreurs HTTP de l'API."""
    def __init__(self, message: str, status_code: Optional[int] = None, response_body: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body

# ── Modèles de données (dataclasses) ──────────────────────

@dataclass
class Pet:
    id: int
    name: str
    tag: Optional[str] = None

@dataclass
class NewPet:
    name: str
    tag: Optional[str] = None


# ── Client principal ──────────────────────────────────────

class PetStoreAPIClient:
    """Client HTTP généré pour accéder à l'API. Généré par Keyce OpenAPI Generator."""

    def __init__(
        self,
        base_url: str = "https://petstore.example.com/v1",
        timeout: int = 30,
    ):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = self.base_url + path
        kwargs.setdefault('timeout', self.timeout)
        response = self.session.request(method, url, **kwargs)
        if not response.ok:
            try:
                body = response.json()
            except Exception:
                body = response.text
            raise APIError(f"Erreur HTTP {response.status_code} : {response.reason}", response.status_code, body)
        try:
            return response.json()
        except Exception:
            return response.text

    def list_pets(self, limit: Optional[int] = None) -> List[Pet]:
        """
        Lister tous les animaux

        Args:
            limit: Optional[int] = None

        Returns:
            List[Pet]
        """
        path = "/pets"
        params = {k: v for k, v in {"limit": limit}.items() if v is not None}
        data = self._request('GET', path, params=params)
        return [Pet(**item) for item in data] if isinstance(data, list) else data

    def create_pet(self, body: NewPet) -> Any:
        """
        Créer un animal

        Args:
            body: NewPet
        """
        path = "/pets"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return data

    def show_pet_by_id(self, petId: str) -> Pet:
        """
        Informations sur un animal

        Args:
            petId: str

        Returns:
            Pet
        """
        path = f"/pets/{petId}"
        data = self._request('GET', path)
        return Pet(**data) if isinstance(data, dict) else data

    def delete_pet(self, petId: str) -> Any:
        """
        Supprimer un animal

        Args:
            petId: str
        """
        path = f"/pets/{petId}"
        data = self._request('DELETE', path)
        return data



# ── Exemple d'utilisation rapide ──────────────────────────
# if __name__ == '__main__':
#     client = PetStoreAPIClient()
#     print(client)  # Remplace par un vrai appel