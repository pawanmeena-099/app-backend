import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

# Debug
print("===== DEBUG =====")
print("MONGO_URI Found:", MONGO_URI is not None)
if MONGO_URI:
    print("First 30 chars:", MONGO_URI[:30])
print("=================")

if not MONGO_URI:
    raise ValueError("⚠️ MONGO_URI environment variable is missing.")

client = AsyncIOMotorClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["tattvago_db"]

users_collection = db["users"]
restaurants_collection = db["restaurants"]
orders_collection = db["orders"]
menu_collection = db["menu"]
riders_collection = db["riders"]

print("⚡ MongoDB Client Initialized Successfully!")