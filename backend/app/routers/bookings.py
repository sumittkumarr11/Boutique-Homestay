
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from app.database import get_db
from app.models.booking import Booking
from app.models.property import Property
from app.models.user import User
from app.schemas.booking import BookingCreate
from app.auth import get_current_user


router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


# CREATE BOOKING
@router.post("/")
def create_booking(
    booking: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check whether property exists
    property = db.query(Property).filter(
        Property.id == booking.property_id
    ).first()

    if not property:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    # Validate booking dates
    if booking.check_in >= booking.check_out:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    if booking.check_in < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    # Check maximum guests
    if booking.guests > property.max_guests:
        raise HTTPException(
            status_code=400,
            detail="Maximum guest limit exceeded"
        )

    # Check property availability
    existing_booking = db.query(Booking).filter(
        Booking.property_id == booking.property_id,
        Booking.check_in < booking.check_out,
        Booking.check_out > booking.check_in,
        Booking.status != "cancelled"
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="Property is already booked for these dates"
        )

    # Calculate total price
    total_nights = (
        booking.check_out - booking.check_in
    ).days

    total_price = (
        total_nights * property.price_per_night
    )

    # Create booking
    new_booking = Booking(
        user_id=current_user.id,
        property_id=property.id,
        check_in=booking.check_in,
        check_out=booking.check_out,
        guests=booking.guests,
        total_price=total_price,
        status="pending"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return {
        "message": "Booking created successfully",
        "booking": {
            "id": new_booking.id,
            "user_id": new_booking.user_id,
            "property_id": new_booking.property_id,
            "check_in": new_booking.check_in,
            "check_out": new_booking.check_out,
            "guests": new_booking.guests,
            "total_price": new_booking.total_price,
            "status": new_booking.status
        }
    }


# GET MY BOOKINGS
@router.get("/my-bookings")
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).all()

    booking_list = []

    for booking in bookings:
        property = db.query(Property).filter(
            Property.id == booking.property_id
        ).first()

        booking_list.append({
            "booking_id": booking.id,
            "property_title": property.title if property else None,
            "location": property.location if property else None,
            "check_in": booking.check_in,
            "check_out": booking.check_out,
            "guests": booking.guests,
            "total_price": booking.total_price,
            "status": booking.status
        })

    return {
        "message": "Your bookings fetched successfully",
        "total_bookings": len(booking_list),
        "bookings": booking_list
    }


# CANCEL BOOKING
@router.patch("/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    # Check whether booking exists
    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    # Check booking ownership
    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to cancel this booking"
        )

    # Check booking status
    if booking.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    # Cancel booking
    booking.status = "cancelled"

    db.commit()
    db.refresh(booking)

    return {
        "message": "Booking cancelled successfully",
        "booking_id": booking.id,
        "status": booking.status
    }