"""Reference FastAPI backend for a PostgreSQL-backed field checklist."""

import hashlib
import json
import os
from uuid import UUID

import jwt
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

app = FastAPI()
bearer = HTTPBearer()


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> str:
    try:
        claims = jwt.decode(
            credentials.credentials,
            os.environ["LAB_JWT_SECRET"],
            algorithms=["HS256"],
            issuer="field-checklist-lab",
            audience="field-checklist-api",
            options={"require": ["exp", "sub", "iss", "aud"]},
        )
        return claims["sub"]
    except jwt.InvalidTokenError as error:
        raise HTTPException(401, "Invalid or expired session") from error


def connection():
    # This small lab uses a connection per request. Production uses a bounded pool.
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


class Change(BaseModel):
    operation_id: UUID
    inspection_id: UUID
    title: str = Field(min_length=1, max_length=120, pattern=r"\S")
    base_version: int = Field(ge=0)


@app.get("/health")
def health():
    with connection() as db:
        db.execute("SELECT 1")
    return {"status": "ok"}


@app.get("/inspections")
def list_inspections(owner: str = Depends(current_user)):
    with connection() as db:
        return db.execute(
            """SELECT id, title, version FROM inspections
               WHERE owner_id=%s ORDER BY id""",
            (owner,),
        ).fetchall()


@app.get("/me")
def me(owner: str = Depends(current_user)):
    return {"owner_id": owner}


@app.post("/inspections/sync")
def sync(change: Change, owner: str = Depends(current_user)):
    serialized = json.dumps(change.model_dump(mode="json"), sort_keys=True)
    fingerprint = hashlib.sha256(serialized.encode()).hexdigest()
    with connection() as db:
        db.execute(
            """INSERT INTO inspection_operations (owner_id, operation_id, fingerprint)
               VALUES (%s,%s,%s) ON CONFLICT DO NOTHING""",
            (owner, change.operation_id, fingerprint),
        )
        operation = db.execute(
            """SELECT fingerprint, response FROM inspection_operations
               WHERE owner_id=%s AND operation_id=%s FOR UPDATE""",
            (owner, change.operation_id),
        ).fetchone()
        if operation["fingerprint"] != fingerprint:
            raise HTTPException(409, "Operation ID has different data")
        if operation["response"] is not None:
            return operation["response"]

        if change.base_version == 0:
            row = db.execute(
                """INSERT INTO inspections(owner_id,id,title,version)
                   VALUES (%s,%s,%s,1) ON CONFLICT DO NOTHING
                   RETURNING id,title,version""",
                (owner, change.inspection_id, change.title),
            ).fetchone()
        else:
            row = db.execute(
                """UPDATE inspections SET title=%s, version=version+1, updated_at=now()
                   WHERE owner_id=%s AND id=%s AND version=%s
                   RETURNING id,title,version""",
                (change.title, owner, change.inspection_id, change.base_version),
            ).fetchone()
        if row is None:
            raise HTTPException(409, "Inspection version conflict; refresh and review")

        response = {**row, "id": str(row["id"])}
        db.execute(
            """UPDATE inspection_operations SET response=%s
               WHERE owner_id=%s AND operation_id=%s""",
            (Jsonb(response), owner, change.operation_id),
        )
        return response
