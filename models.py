from sqlalchemy import Column, String, Boolean, DateTime, DECIMAL, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base # Ek baar declare karne ke liye
import uuid
from datetime import datetime
from database import Base # Sirf yahan se lenge

# 🚀 FIX 1: Hum yahan doosra Base nahi banayenge.

class User(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(String(100), nullable=False)
    phone_number = Column(String(15), unique=True, nullable=False)
    email = Column(String(255), unique=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    # 🚀 FIX: exact local time
    created_at = Column(DateTime, default=datetime.now)

class Restaurant(Base):
    __tablename__ = "restaurants"

    restaurant_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True) # ✅ Make sure it allows null
    address = Column(Text, nullable=False)    # Isko default pass kiya gaya hai main.py mein
    is_open = Column(Boolean, default=True)
    rating = Column(DECIMAL(2, 1), default=0.0)
    image_url = Column(String, nullable=True)
    
    phone = Column(String, unique=True, index=True, nullable=True) 
    password = Column(String, nullable=True)                       
    
    menu_items = relationship("MenuItem", back_populates="restaurant")

class MenuItem(Base):
    __tablename__ = "menu_items"

    item_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"))
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    is_veg = Column(Boolean, nullable=False)
    is_available = Column(Boolean, default=True)
    image_url = Column(String, nullable=True)

    restaurant = relationship("Restaurant", back_populates="menu_items")
    
class Order(Base):
    __tablename__ = "orders"

    order_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    restaurant_id = Column(UUID(as_uuid=True), ForeignKey("restaurants.restaurant_id"))
    status = Column(String(50), default="PENDING")
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    delivery_address = Column(Text, nullable=False)
    
    # 🚀 FIX: Exact local time
    created_at = Column(DateTime, default=datetime.now)
    
    food_rating = Column(Integer, default=0, nullable=True)
    delivery_rating = Column(Integer, default=0, nullable=True)

    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = "order_items"

    order_item_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.order_id", ondelete="CASCADE"))
    item_id = Column(UUID(as_uuid=True), ForeignKey("menu_items.item_id"))
    quantity = Column(Integer, nullable=False)
    price_at_time_of_order = Column(DECIMAL(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    
    
class Rider(Base):
    __tablename__ = "riders"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    
    is_onboarded = Column(Boolean, default=False) 
    is_online = Column(Boolean, default=False) 

    # --- Onboarding & KYC Fields ---
    language = Column(String, nullable=True)
    city = Column(String, nullable=True)
    vehicle_type = Column(String, nullable=True)       
    aadhaar_number = Column(String, unique=True, nullable=True)
    selfie_url = Column(String, nullable=True)         
    payment_plan = Column(String, nullable=True)       
    
    # 🚀 FIX: Riders mein bhi datetime.now lagayenge
    created_at = Column(DateTime, default=datetime.now)