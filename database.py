import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

# Safety Check: Agar MONGO_URI .env ya Railway variables mein nahi mila toh turant error dega
if not MONGO_URI:
    raise ValueError("⚠️ MONGO_URI environment variable is missing. Please check your .env file or Railway variables.")

# 🚀 Tweak: serverSelectionTimeoutMS add kiya taaki network delay ko handle kar sake
client = AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=5000)

db = client.tattvago_db

users_collection = db.get_collection("users")
restaurants_collection = db.get_collection("restaurants")
orders_collection = db.get_collection("orders")
menu_collection = db.get_collection("menu")
riders_collection = db.get_collection("riders")

print("⚡ MongoDB Client Initialized Successfully!")