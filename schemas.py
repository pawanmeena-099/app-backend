from pydantic import BaseModel
from uuid import UUID
from typing import List, Optional
from datetime import datetime

# Yeh wo data hai jo Mobile App hume bhejegai (Signup ke time)
class UserCreate(BaseModel):
    full_name: str
    phone_number: str
    email: str
    password: str

# Yeh wo data hai jo hum wapas Mobile App ko bhejenge (Password hide karke for security)
class UserResponse(BaseModel):
    user_id: UUID
    full_name: str
    phone_number: str

    # Yeh config batata hai ki Pydantic SQLAlchemy model ko samajh sake
    class Config:
        from_attributes = True

# Menu Item Schemas
class MenuItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    is_veg: bool
    # 👇 NAYA: Image URL for menu item
    image_url: Optional[str] = None

class MenuItemResponse(BaseModel):
    item_id: UUID
    name: str
    price: float
    is_veg: bool
    is_available: bool
    # 👇 NAYA: Image URL for menu item response
    image_url: Optional[str] = None

    class Config:
        from_attributes = True

# Restaurant Schemas
class RestaurantCreate(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    # 👇 NAYA: Image URL for restaurant banner
    image_url: Optional[str] = None

class RestaurantResponse(BaseModel):
    restaurant_id: UUID
    name: str
    address: str
    is_open: bool
    rating: float
    # 👇 NAYA: Image URL for restaurant banner response
    image_url: Optional[str] = None
    menu_items: List[MenuItemResponse] = [] # Yeh automatically is restaurant ka menu list kar dega!

    class Config:
        from_attributes = True
        

# Order Item Schemas
class OrderItemCreate(BaseModel):
    item_id: UUID
    quantity: int

class OrderItemResponse(BaseModel):
    item_id: UUID
    item_name: Optional[str] = "Delicious Item" # Added item name
    quantity: int
    price_at_time_of_order: float
    image_url: Optional[str] = None # Added image url

    class Config:
        from_attributes = True

# Order Schemas
class OrderCreate(BaseModel):
    # user_id yahan se hata diya gaya hai! Security!
    restaurant_id: UUID
    delivery_address: str
    items: List[OrderItemCreate] # Array of items user wants to buy

class OrderResponse(BaseModel):
    order_id: UUID
    user_id: UUID
    restaurant_id: UUID
    status: str
    total_amount: float
    delivery_address: str
    
    # 👇 🚀 YE TEEN LINES ADD KI HAIN (Date, Time aur Ratings ke liye) 👇
    created_at: Optional[datetime] = None
    food_rating: Optional[int] = 0
    delivery_rating: Optional[int] = 0
    
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True       
        
# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str        
    
# OTP Schemas
class SendOTPRequest(BaseModel):
    phone_number: str

class VerifyOTPRequest(BaseModel):
    phone_number: str
    otp: str