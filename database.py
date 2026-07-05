import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

# 🚀 Tweak: serverSelectionTimeoutMS add kiya taaki network delay ko handle kar sake
client = AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=5000)

db = client.tattvago_db

users_collection = db.get_collection("users")
restaurants_collection = db.get_collection("restaurants")
orders_collection = db.get_collection("orders")
menu_collection = db.get_collection("menu")
riders_collection = db.get_collection("riders")

print("⚡ MongoDB Connected Successfully!")