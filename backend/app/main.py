
from fastapi import FastAPI

from app.database import engine, Base
from app.models.user import User
from app.models.property import Property
from app.models.booking import Booking
from app.routers.users import router as user_router
from app.routers.properties import router as property_router
from app.routers.bookings import router as booking_router

app = FastAPI(
    title="Boutique Homestay Booking Platform",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Connect users router
app.include_router(user_router)
app.include_router(property_router)
app.include_router(booking_router)


@app.get("/")
async def home():
    return {
        "message": "Welcome to Boutique Homestay Booking Platform",
        "status": "Backend is running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
