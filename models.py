from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, Text, ForeignKey
from geoalchemy2 import Geometry

class Base(DeclarativeBase):
    pass

class Localidad(Base):
    __tablename__ = "localidades"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    geom = mapped_column(Geometry(geometry_type="MULTIPOLYGON", srid=4326), nullable=False)

class Barrio(Base):
    __tablename__ = "barrios"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    localidad_id: Mapped[int] = mapped_column(ForeignKey("localidades.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    geom = mapped_column(Geometry(geometry_type="MULTIPOLYGON", srid=4326), nullable=False)
