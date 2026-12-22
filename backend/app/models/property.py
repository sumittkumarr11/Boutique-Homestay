
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from app.database import Base


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(150), nullable=False)

    description = Column(Text, nullable=False)

    location = Column(String(200), nullable=False)

    price_per_night = Column(Float, nullable=False)

    max_guests = Column(Integer, nullable=False)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
