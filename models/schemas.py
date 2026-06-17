from pydantic import BaseModel, ConfigDict
from typing import Optional, Any, List, Generic, TypeVar

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    total: int
    limit: int
    offset: int


# --- Weapons ---
class WeaponCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    weight: Optional[float] = None
    attack: Optional[Any] = None
    defence: Optional[Any] = None
    scales_with: Optional[Any] = None
    required_attributes: Optional[Any] = None

class WeaponResponse(WeaponCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Armors ---
class ArmorCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    weight: Optional[float] = None
    dmg_negation: Optional[Any] = None
    resistance: Optional[Any] = None

class ArmorResponse(ArmorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Shields ---
class ShieldCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    weight: Optional[float] = None
    attack: Optional[Any] = None
    defence: Optional[Any] = None
    scales_with: Optional[Any] = None
    required_attributes: Optional[Any] = None

class ShieldResponse(ShieldCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Ammos ---
class AmmoCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    attack_power: Optional[Any] = None
    passive: Optional[str] = None

class AmmoResponse(AmmoCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Bosses ---
class BossCreate(BaseModel):
    name: str
    image: Optional[str] = None
    region: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    drops: Optional[Any] = None
    health_points: Optional[str] = None

class BossResponse(BossCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Locations ---
class LocationCreate(BaseModel):
    name: str
    image: Optional[str] = None
    region: Optional[str] = None
    description: Optional[str] = None

class LocationResponse(LocationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Sorceries ---
class SorceryCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    cost: Optional[int] = None
    slots: Optional[int] = None
    effects: Optional[str] = None
    requires: Optional[Any] = None

class SorceryResponse(SorceryCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Incantations ---
class IncantationCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    cost: Optional[int] = None
    slots: Optional[int] = None
    effects: Optional[str] = None
    requires: Optional[Any] = None

class IncantationResponse(IncantationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Items ---
class ItemCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    effect: Optional[str] = None
    obtained_from: Optional[str] = None

class ItemResponse(ItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Talismans ---
class TalismanCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    effect: Optional[str] = None

class TalismanResponse(TalismanCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Ashes ---
class AshCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    affinity: Optional[str] = None
    skill: Optional[str] = None

class AshResponse(AshCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Spirits ---
class SpiritCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    fp_cost: Optional[int] = None
    hp_cost: Optional[int] = None
    effect: Optional[str] = None

class SpiritResponse(SpiritCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Classes ---
class ClassCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    stats: Optional[Any] = None

class ClassResponse(ClassCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- NPCs ---
class NPCCreate(BaseModel):
    name: str
    image: Optional[str] = None
    quote: Optional[str] = None
    location: Optional[str] = None
    role: Optional[str] = None

class NPCResponse(NPCCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


# --- Creatures ---
class CreatureCreate(BaseModel):
    name: str
    image: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    drops: Optional[Any] = None

class CreatureResponse(CreatureCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
