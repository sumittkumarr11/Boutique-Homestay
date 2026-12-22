
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.property import Property
from app.models.user import User
from app.schemas.property import PropertyCreate
from app.auth import get_current_user

router = APIRouter(
    prefix="/api/properties",
    tags=["Properties"]
)


# CREATE PROPERTY
@router.post("/")
def create_property(
    property: PropertyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_property = Property(
        title=property.title,
        description=property.description,
        location=property.location,
        price_per_night=property.price_per_night,
        max_guests=property.max_guests,
        owner_id=current_user.id
    )

    db.add(new_property)
    db.commit()
    db.refresh(new_property)

    return {
        "message": "Property created successfully",
        "property": {
            "id": new_property.id,
            "title": new_property.title,
            "description": new_property.description,
            "location": new_property.location,
            "price_per_night": new_property.price_per_night,
            "max_guests": new_property.max_guests,
            "owner_id": new_property.owner_id
        }
    }


# GET ALL PROPERTIES
@router.get("/")
def get_all_properties(db: Session = Depends(get_db)):
    properties = db.query(Property).all()

    return {
        "message": "Properties fetched successfully",
        "total_properties": len(properties),
        "properties": properties
    }


# SEARCH, FILTER AND SORT PROPERTIES
@router.get("/search")
def search_properties(
    location: str = None,
    min_price: float = None,
    max_price: float = None,
    guests: int = None,
    sort_by: str = "none",
    db: Session = Depends(get_db)
):
    query = db.query(Property)

    # Filter by location
    if location:
        query = query.filter(
            Property.location.ilike(f"%{location}%")
        )

    # Filter by minimum price
    if min_price is not None:
        query = query.filter(
            Property.price_per_night >= min_price
        )

    # Filter by maximum price
    if max_price is not None:
        query = query.filter(
            Property.price_per_night <= max_price
        )

    # Filter by number of guests
    if guests is not None:
        query = query.filter(
            Property.max_guests >= guests
        )

    # Sort properties by price
    if sort_by == "low":
        query = query.order_by(
            Property.price_per_night.asc()
        )

    elif sort_by == "high":
        query = query.order_by(
            Property.price_per_night.desc()
        )

    properties = query.all()

    return {
        "message": "Properties fetched successfully",
        "total_properties": len(properties),
        "properties": properties
    }


# GET PROPERTY BY ID
@router.get("/{property_id}")
def get_property_by_id(
    property_id: int,
    db: Session = Depends(get_db)
):
    property = db.query(Property).filter(
        Property.id == property_id
    ).first()

    if not property:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    return {
        "message": "Property fetched successfully",
        "property": {
            "id": property.id,
            "title": property.title,
            "description": property.description,
            "location": property.location,
            "price_per_night": property.price_per_night,
            "max_guests": property.max_guests,
            "owner_id": property.owner_id
        }
    }


# UPDATE PROPERTY
@router.put("/{property_id}")
def update_property(
    property_id: int,
    property_data: PropertyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_property = db.query(Property).filter(
        Property.id == property_id
    ).first()

    if not existing_property:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    if existing_property.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this property"
        )

    existing_property.title = property_data.title
    existing_property.description = property_data.description
    existing_property.location = property_data.location
    existing_property.price_per_night = property_data.price_per_night
    existing_property.max_guests = property_data.max_guests

    db.commit()
    db.refresh(existing_property)

    return {
        "message": "Property updated successfully",
        "property": {
            "id": existing_property.id,
            "title": existing_property.title,
            "description": existing_property.description,
            "location": existing_property.location,
            "price_per_night": existing_property.price_per_night,
            "max_guests": existing_property.max_guests,
            "owner_id": existing_property.owner_id
        }
    }


# DELETE PROPERTY
@router.delete("/{property_id}")
def delete_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_property = db.query(Property).filter(
        Property.id == property_id
    ).first()

    if not existing_property:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    if existing_property.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this property"
        )

    db.delete(existing_property)
    db.commit()

    return {
        "message": "Property deleted successfully"
    }
