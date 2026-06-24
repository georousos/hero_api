from sqlmodel import SQLModel, Field
from typing import Optional


# ── Πίνακας χρηστών ──
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    is_admin: bool = False


# ── Πίνακας ηρώων ──
class Hero(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, min_length=3)
    power: str = Field(min_length=3)
    level: int = Field(default=1, ge=1, le=100)
    active: bool = True


# ── Πίνακας αποστολών ──
class Mission(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(min_length=5)
    difficulty: int = Field(ge=1, le=10)
    completed: bool = False
    hero_id: int = Field(foreign_key="hero.id")


# ── Schemas για requests (χωρίς id) ──
class HeroUpdate(SQLModel):
    name: Optional[str] = Field(default=None, min_length=3)
    power: Optional[str] = Field(default=None, min_length=3)
    level: Optional[int] = Field(default=None, ge=1, le=100)
    active: Optional[bool] = None


class MissionUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=5)
    difficulty: Optional[int] = Field(default=None, ge=1, le=10)
    completed: Optional[bool] = None