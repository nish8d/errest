from sqlalchemy import Column, Text, Numeric, Integer
from sqlalchemy.dialects.postgresql import JSONB
from db.connection import Base


class Weapon(Base):
    __tablename__ = "weapons"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    category = Column(Text)
    weight = Column(Numeric)
    attack = Column(JSONB)
    defence = Column(JSONB)
    scales_with = Column(JSONB)
    required_attributes = Column(JSONB)


class Armor(Base):
    __tablename__ = "armors"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    category = Column(Text)
    weight = Column(Numeric)
    dmg_negation = Column(JSONB)
    resistance = Column(JSONB)


class Shield(Base):
    __tablename__ = "shields"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    category = Column(Text)
    weight = Column(Numeric)
    attack = Column(JSONB)
    defence = Column(JSONB)
    scales_with = Column(JSONB)
    required_attributes = Column(JSONB)


class Ammo(Base):
    __tablename__ = "ammos"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    type = Column(Text)
    attack_power = Column(JSONB)
    passive = Column(Text)


class Boss(Base):
    __tablename__ = "bosses"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    region = Column(Text)
    description = Column(Text)
    location = Column(Text)
    drops = Column(JSONB)
    health_points = Column(Text)


class Location(Base):
    __tablename__ = "locations"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    region = Column(Text)
    description = Column(Text)


class Sorcery(Base):
    __tablename__ = "sorceries"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    type = Column(Text)
    cost = Column(Integer)
    slots = Column(Integer)
    effects = Column(Text)
    requires = Column(JSONB)


class Incantation(Base):
    __tablename__ = "incantations"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    type = Column(Text)
    cost = Column(Integer)
    slots = Column(Integer)
    effects = Column(Text)
    requires = Column(JSONB)


class Item(Base):
    __tablename__ = "items"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    type = Column(Text)
    effect = Column(Text)
    obtained_from = Column(Text)


class Talisman(Base):
    __tablename__ = "talismans"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    effect = Column(Text)


class Ash(Base):
    __tablename__ = "ashes"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    affinity = Column(Text)
    skill = Column(Text)


class Spirit(Base):
    __tablename__ = "spirits"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    fp_cost = Column(Integer)
    hp_cost = Column(Integer)
    effect = Column(Text)


class Class_(Base):
    __tablename__ = "classes"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    stats = Column(JSONB)


class NPC(Base):
    __tablename__ = "npcs"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    quote = Column(Text)
    location = Column(Text)
    role = Column(Text)


class Creature(Base):
    __tablename__ = "creatures"
    id = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)
    image = Column(Text)
    description = Column(Text)
    location = Column(Text)
    drops = Column(JSONB)
