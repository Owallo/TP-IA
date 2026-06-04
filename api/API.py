"""
API REST FastAPI - Gestion d'utilisateurs
Stockage en mémoire avec dictionnaire
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field, field_validator

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="User Management API",
    description="API REST pour la gestion d'utilisateurs avec FastAPI et stockage en mémoire.",
    version="1.0.0",
    contact={"name": "Demo API"},
)

# ── In-memory store ───────────────────────────────────────────────────────────
users_db: dict[int, dict] = {}
_id_counter: int = 0


def _next_id() -> int:
    global _id_counter
    _id_counter += 1
    return _id_counter


# ── Schemas ───────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["alice"])
    email: EmailStr = Field(..., examples=["alice@example.com"])

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Le nom d'utilisateur ne peut contenir que des lettres, chiffres, _ et -")
        return v.strip()


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Le nom d'utilisateur ne peut contenir que des lettres, chiffres, _ et -")
        return v.strip() if v else v


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    is_active: bool


class PaginatedUsers(BaseModel):
    total: int
    skip: int
    limit: int
    users: list[UserOut]


# ── Helpers ───────────────────────────────────────────────────────────────────
def _username_exists(username: str, exclude_id: Optional[int] = None) -> bool:
    return any(
        u["username"].lower() == username.lower()
        for uid, u in users_db.items()
        if uid != exclude_id
    )


def _email_exists(email: str, exclude_id: Optional[int] = None) -> bool:
    return any(
        u["email"].lower() == email.lower()
        for uid, u in users_db.items()
        if uid != exclude_id
    )


def _get_or_404(user_id: int) -> dict:
    user = users_db.get(user_id)
    if user is None:
        logger.warning("Utilisateur introuvable : id=%d", user_id)
        raise HTTPException(status_code=404, detail=f"Utilisateur {user_id} introuvable.")
    return user


# ── Endpoints ─────────────────────────────────────────────────────────────────
@app.post(
    "/users",
    response_model=UserOut,
    status_code=201,
    summary="Créer un utilisateur",
    tags=["Users"],
)
def create_user(payload: UserCreate):
    """Crée un nouvel utilisateur. Le username et l'email doivent être uniques."""
    if _username_exists(payload.username):
        logger.warning("Création refusée – username déjà pris : %s", payload.username)
        raise HTTPException(status_code=400, detail="Ce nom d'utilisateur est déjà utilisé.")
    if _email_exists(payload.email):
        logger.warning("Création refusée – email déjà pris : %s", payload.email)
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")

    user_id = _next_id()
    user = {
        "id": user_id,
        "username": payload.username,
        "email": payload.email,
        "created_at": datetime.now(timezone.utc),
        "is_active": True,
    }
    users_db[user_id] = user
    logger.info("Utilisateur créé : id=%d username=%s", user_id, payload.username)
    return user


@app.get(
    "/users",
    response_model=PaginatedUsers,
    summary="Lister les utilisateurs",
    tags=["Users"],
)
def list_users(
    skip: int = Query(0, ge=0, description="Nombre d'enregistrements à sauter"),
    limit: int = Query(10, ge=1, le=100, description="Nombre maximum de résultats"),
):
    """Retourne la liste paginée de tous les utilisateurs."""
    all_users = list(users_db.values())
    total = len(all_users)
    page = all_users[skip : skip + limit]
    logger.info("Liste utilisateurs demandée : skip=%d limit=%d total=%d", skip, limit, total)
    return PaginatedUsers(total=total, skip=skip, limit=limit, users=page)


@app.get(
    "/users/{user_id}",
    response_model=UserOut,
    summary="Obtenir un utilisateur par ID",
    tags=["Users"],
)
def get_user(user_id: int):
    """Retourne un utilisateur selon son identifiant."""
    user = _get_or_404(user_id)
    logger.info("Utilisateur consulté : id=%d", user_id)
    return user


@app.put(
    "/users/{user_id}",
    response_model=UserOut,
    summary="Modifier un utilisateur",
    tags=["Users"],
)
def update_user(user_id: int, payload: UserUpdate):
    """Met à jour les champs fournis d'un utilisateur existant."""
    user = _get_or_404(user_id)

    if payload.username is not None and payload.username != user["username"]:
        if _username_exists(payload.username, exclude_id=user_id):
            raise HTTPException(status_code=400, detail="Ce nom d'utilisateur est déjà utilisé.")
        user["username"] = payload.username

    if payload.email is not None and payload.email != user["email"]:
        if _email_exists(payload.email, exclude_id=user_id):
            raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")
        user["email"] = payload.email

    if payload.is_active is not None:
        user["is_active"] = payload.is_active

    logger.info("Utilisateur modifié : id=%d", user_id)
    return user


@app.delete(
    "/users/{user_id}",
    status_code=204,
    summary="Supprimer un utilisateur",
    tags=["Users"],
)
def delete_user(user_id: int):
    """Supprime définitivement un utilisateur."""
    _get_or_404(user_id)
    del users_db[user_id]
    logger.info("Utilisateur supprimé : id=%d", user_id)
    return None


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["System"], summary="Vérification de l'état de l'API")
def health():
    return {"status": "ok", "users_count": len(users_db)}