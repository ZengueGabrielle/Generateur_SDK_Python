"""
SDK Python pour : API Gestion des Inscriptions Scolaires
Version API      : 1.0.0
Généré par       : Keyce OpenAPI Generator
Date             : 2026-04-25 15:54

Usage :
    from api_gestion_des_inscriptions_scolaires_client import *
    client = APIGestiondesInscriptionsScolairesClient()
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
class Etudiant:
    id: Optional[int] = None
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[str] = None
    dateNaissance: Optional[str] = None
    telephone: Optional[str] = None
    classe: Optional[str] = None
    createdAt: Optional[str] = None

@dataclass
class EtudiantInput:
    nom: str
    prenom: str
    email: str
    dateNaissance: str
    telephone: Optional[str] = None
    classe: Optional[str] = None

@dataclass
class Cours:
    id: Optional[int] = None
    code: Optional[str] = None
    intitule: Optional[str] = None
    credits: Optional[int] = None
    heures: Optional[int] = None
    professeurId: Optional[int] = None
    description: Optional[str] = None

@dataclass
class CoursInput:
    code: str
    intitule: str
    credits: int
    heures: Optional[int] = None
    professeurId: Optional[int] = None
    description: Optional[str] = None

@dataclass
class Inscription:
    id: Optional[int] = None
    etudiantId: Optional[int] = None
    coursId: Optional[int] = None
    dateInscription: Optional[str] = None
    statut: Optional[str] = None

@dataclass
class InscriptionInput:
    etudiantId: int
    coursId: int

@dataclass
class Professeur:
    id: Optional[int] = None
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[str] = None
    specialite: Optional[str] = None
    telephone: Optional[str] = None

@dataclass
class ProfesseurInput:
    nom: str
    prenom: str
    email: str
    specialite: Optional[str] = None
    telephone: Optional[str] = None

@dataclass
class Note:
    id: Optional[int] = None
    etudiantId: Optional[int] = None
    coursId: Optional[int] = None
    valeur: Optional[float] = None
    type: Optional[str] = None
    date: Optional[str] = None

@dataclass
class NoteInput:
    etudiantId: int
    coursId: int
    valeur: float
    type: str
    date: Optional[str] = None

@dataclass
class Error:
    code: Optional[int] = None
    message: Optional[str] = None


# ── Client principal ──────────────────────────────────────

class APIGestiondesInscriptionsScolairesClient:
    """Client HTTP généré pour accéder à l'API. Généré par Keyce OpenAPI Generator."""

    def __init__(
        self,
        base_url: str = "http://localhost:3000/api/v1",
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

    def get_etudiants(self, page: Optional[int] = None, limit: Optional[int] = None) -> Any:
        """
        Liste tous les étudiants

        Args:
            page: Optional[int] = None
            limit: Optional[int] = None
        """
        path = "/etudiants"
        params = {k: v for k, v in {"page": page, "limit": limit}.items() if v is not None}
        data = self._request('GET', path, params=params)
        return data

    def create_etudiant(self, body: EtudiantInput) -> Etudiant:
        """
        Créer un nouvel étudiant

        Args:
            body: EtudiantInput

        Returns:
            Etudiant
        """
        path = "/etudiants"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Etudiant(**data) if isinstance(data, dict) else data

    def get_etudiant_by_id(self) -> Etudiant:
        """
        Récupérer un étudiant par ID

        Returns:
            Etudiant
        """
        path = "/etudiants/{id}"
        data = self._request('GET', path)
        return Etudiant(**data) if isinstance(data, dict) else data

    def update_etudiant(self, body: EtudiantInput) -> Etudiant:
        """
        Mettre à jour un étudiant

        Args:
            body: EtudiantInput

        Returns:
            Etudiant
        """
        path = "/etudiants/{id}"
        data = self._request('PUT', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Etudiant(**data) if isinstance(data, dict) else data

    def delete_etudiant(self) -> Any:
        """
        Supprimer un étudiant
        """
        path = "/etudiants/{id}"
        data = self._request('DELETE', path)
        return data

    def get_cours(self) -> List[Cours]:
        """
        Liste tous les cours

        Returns:
            List[Cours]
        """
        path = "/cours"
        data = self._request('GET', path)
        return [Cours(**item) for item in data] if isinstance(data, list) else data

    def create_cours(self, body: CoursInput) -> Cours:
        """
        Créer un cours

        Args:
            body: CoursInput

        Returns:
            Cours
        """
        path = "/cours"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Cours(**data) if isinstance(data, dict) else data

    def get_cours_by_id(self) -> Cours:
        """
        Récupérer un cours par ID

        Returns:
            Cours
        """
        path = "/cours/{id}"
        data = self._request('GET', path)
        return Cours(**data) if isinstance(data, dict) else data

    def update_cours(self, body: CoursInput) -> Cours:
        """
        Mettre à jour un cours

        Args:
            body: CoursInput

        Returns:
            Cours
        """
        path = "/cours/{id}"
        data = self._request('PUT', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Cours(**data) if isinstance(data, dict) else data

    def delete_cours(self) -> Any:
        """
        Supprimer un cours
        """
        path = "/cours/{id}"
        data = self._request('DELETE', path)
        return data

    def get_inscriptions(self) -> List[Inscription]:
        """
        Liste toutes les inscriptions

        Returns:
            List[Inscription]
        """
        path = "/inscriptions"
        data = self._request('GET', path)
        return [Inscription(**item) for item in data] if isinstance(data, list) else data

    def create_inscription(self, body: InscriptionInput) -> Inscription:
        """
        Créer une inscription

        Args:
            body: InscriptionInput

        Returns:
            Inscription
        """
        path = "/inscriptions"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Inscription(**data) if isinstance(data, dict) else data

    def get_inscription_by_id(self) -> Inscription:
        """
        Récupérer une inscription

        Returns:
            Inscription
        """
        path = "/inscriptions/{id}"
        data = self._request('GET', path)
        return Inscription(**data) if isinstance(data, dict) else data

    def delete_inscription(self) -> Any:
        """
        Annuler une inscription
        """
        path = "/inscriptions/{id}"
        data = self._request('DELETE', path)
        return data

    def get_professeurs(self) -> List[Professeur]:
        """
        Liste tous les professeurs

        Returns:
            List[Professeur]
        """
        path = "/professeurs"
        data = self._request('GET', path)
        return [Professeur(**item) for item in data] if isinstance(data, list) else data

    def create_professeur(self, body: ProfesseurInput) -> Professeur:
        """
        Créer un professeur

        Args:
            body: ProfesseurInput

        Returns:
            Professeur
        """
        path = "/professeurs"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Professeur(**data) if isinstance(data, dict) else data

    def create_note(self, body: NoteInput) -> Note:
        """
        Attribuer une note à un étudiant

        Args:
            body: NoteInput

        Returns:
            Note
        """
        path = "/notes"
        data = self._request('POST', path, json=asdict(body) if hasattr(body, '__dataclass_fields__') else body)
        return Note(**data) if isinstance(data, dict) else data

    def get_notes_by_etudiant(self) -> List[Note]:
        """
        Notes d'un étudiant

        Returns:
            List[Note]
        """
        path = "/etudiants/{id}/notes"
        data = self._request('GET', path)
        return [Note(**item) for item in data] if isinstance(data, list) else data



# ── Exemple d'utilisation rapide ──────────────────────────
# if __name__ == '__main__':
#     client = APIGestiondesInscriptionsScolairesClient()
#     print(client)  # Remplace par un vrai appel