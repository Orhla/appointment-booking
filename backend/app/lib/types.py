from dataclasses import dataclass
from app.models.user import Role

@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str

@dataclass(frozen=True)
class Principal:
    id: int
    role: Role