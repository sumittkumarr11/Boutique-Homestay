from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False)

    check_in = Column(Date, nullable=False)

    check_out = Column(Date, nullable=False)

    guests = Column(Integer, nullable=False)

    total_price = Column(Float, nullable=False)

    status = Column(String(50), default="pending", nullable=False)