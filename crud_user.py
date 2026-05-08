import uuid
from sqlalchemy.orm import Session
from app.core.database import schemas
from app.core.database.models import models


def get_user(db: Session, user_id: uuid.UUID):
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_google_id(db: Session, google_id: str):
    return db.query(models.User).filter(models.User.google_id == google_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        google_id=user.google_id,
        microsoft_id=user.microsoft_id,  # <- nuevo
        email=user.email,
        name=user.name,
        avatar_url=user.avatar_url,
        provider=user.provider,          # <- nuevo
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_or_create_user(db: Session, payload: dict) -> models.User:
    """Busca un usuario por email. Si existe, vincula el proveedor nuevo si aplica.
    Si no existe, lo crea con los datos del proveedor correspondiente."""

    email = payload.get("email")
    provider = payload.get("provider", "google")
    sub = payload.get("sub")

    # 1. Buscar por email (cubre el caso de mismo email en distintos proveedores)
    user = get_user_by_email(db, email)

    if user:
        # Usuario ya existe — vincular proveedor nuevo si no estaba vinculado
        changed = False

        if provider == "google" and not user.google_id and sub:
            user.google_id = sub
            changed = True

        if provider == "azure-ad" and not user.microsoft_id and sub:
            user.microsoft_id = sub
            changed = True

        # Actualizar nombre y avatar si vienen en el token y estaban vacíos
        if payload.get("name") and not user.name:
            user.name = payload.get("name")
            changed = True

        if payload.get("picture") and not user.avatar_url:
            user.avatar_url = payload.get("picture")
            changed = True

        if changed:
            db.commit()
            db.refresh(user)

        return user

    # 2. Usuario nuevo — crear según proveedor
    user_data = schemas.UserCreate(
        email=email,
        name=payload.get("name"),
        avatar_url=payload.get("picture"),
        provider=provider,
        google_id=sub if provider == "google" else None,
        microsoft_id=sub if provider == "azure-ad" else None,
    )
    return create_user(db, user_data)