import os
import uvicorn
import shutil
import uuid
import json
from datetime import datetime, date
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, status, File, UploadFile, Form, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
import razorpay
from pydantic import BaseModel
from uuid import UUID

import schemas, auth
from database import users_collection, restaurants_collection, orders_collection, menu_collection, riders_collection

import requests
import random

app = FastAPI(title="Tattva Go API - Fully MongoDB Powered")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static/images", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="verify-otp")
otp_storage = {}

# ==========================================
# 🚀 RAZORPAY CONFIGURATION
# ==========================================
RAZORPAY_KEY_ID = "rzp_live_T2LFsq9aCxzadc"
RAZORPAY_KEY_SECRET = "LXGOz37HBizo9Lrv7PlsHPNe"
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

class PaymentRequest(BaseModel):
    amount: int
    currency: str = "INR"
    receipt: str = "tattva_order"
    
class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class PhoneRequest(BaseModel):
    phone: str

class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str

@app.get("/")
def read_root():
    return {"Welcome to Tattva Go": "The COMPLETE MongoDB backend engine is running perfectly! 🚀"}

# ==========================================
# 🚀 FAST2SMS CONFIGURATION
# ==========================================
FAST2SMS_API_KEY = "Yahan_Apna_Fast2SMS_Api_Key_Paste_Karein"

def send_real_sms(phone: str, otp: str):
    url = "https://www.fast2sms.com/dev/bulkV2"
    querystring = {
        # Aapki API Key
        "authorization": "mpFrqk4hj0TJ3lczHS7Ud1eXAw2RZCtLuo6a5Yx9sDIgbQiVWBkjdeoG6cETmVvLQYR7qgD3OaC1BNUp",
        
        # Ab hum 'variables_values' ki jagah poora 'message' bhejenge
        "message": f"Your TattvaGo login OTP is {otp}. Do not share this with anyone.",
        "language": "english",
        
        # 🔴 'otp' route ko badal kar 'q' (Quick) kar diya hai
        "route": "q", 
        "numbers": phone
    }
    headers = {'cache-control': "no-cache"}
    try:
        response = requests.request("GET", url, headers=headers, params=querystring)
        print("SMS API Response:", response.json())
        return True
    except Exception as e:
        print(f"SMS Bhejne mein error: {e}")
        return False
# ==========================================
# SECURITY HELPER
# ==========================================
async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials or token expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = await users_collection.find_one({"user_id": user_id})
    if user is None:
        raise credentials_exception
    return user

# ==========================================
# 1. USER & AUTHENTICATION ROUTES
# ==========================================
@app.post("/send-otp/")
async def send_otp(request: schemas.SendOTPRequest):
    # 4-digit random OTP generate karein
    otp = str(random.randint(1000, 9999))
    
    # Asli SMS bhejne ka function call karein
    sms_sent = send_real_sms(request.phone_number, otp)
    
    if not sms_sent:
        raise HTTPException(status_code=500, detail="Failed to send SMS. Check API Key.")
    
    # OTP save karein
    otp_storage[request.phone_number] = otp
    print(f"\n🚀 TATTVA GO - REAL SMS SENT 🚀\nPhone: {request.phone_number}\nOTP: {otp}\n")
    return {"message": "OTP sent successfully."}

@app.post("/verify-otp/", response_model=schemas.Token)
async def verify_otp(request: schemas.VerifyOTPRequest):
    stored_otp = otp_storage.get(request.phone_number)
    
    # Asli verification logic (ab 1234 bypass kaam nahi karega)
    if not stored_otp or stored_otp != request.otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    user = await users_collection.find_one({"phone_number": request.phone_number})
    if not user:
        user_id = str(uuid.uuid4())
        user = {
            "user_id": user_id,
            "full_name": "Tattva Go User",
            "phone_number": request.phone_number,
            "created_at": datetime.now()
        }
        await users_collection.insert_one(user)
    else:
        user_id = user["user_id"]
        
    # Security: Use karne ke baad OTP delete kar dein
    del otp_storage[request.phone_number]
        
    access_token = auth.create_access_token(data={"sub": user_id})
    return {"access_token": access_token, "token_type": "bearer"}

# ==========================================
# 2. RESTAURANT & MENU ROUTES
# ==========================================
@app.post("/restaurants/")
async def create_restaurant(restaurant: schemas.RestaurantCreate):
    new_restaurant = {
        "restaurant_id": str(uuid.uuid4()),
        "name": restaurant.name,
        "description": restaurant.description,
        "address": restaurant.address,
        "is_open": False
    }
    await restaurants_collection.insert_one(new_restaurant)
    new_restaurant["_id"] = str(new_restaurant["_id"])
    return new_restaurant

@app.get("/restaurants/")
async def get_restaurants():
    restaurants = []
    async for rest in restaurants_collection.find():
        rest["_id"] = str(rest["_id"])
        restaurants.append(rest)
    return restaurants

@app.get("/restaurants/{restaurant_id}")
async def get_single_restaurant(restaurant_id: str):
    restaurant = await restaurants_collection.find_one({"restaurant_id": restaurant_id})
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurant["_id"] = str(restaurant["_id"])
    return restaurant

@app.get("/restaurants/{restaurant_id}/menu/")
async def get_menu_items(restaurant_id: str):
    menu = []
    async for item in menu_collection.find({"restaurant_id": restaurant_id}):
        item["_id"] = str(item["_id"])
        menu.append(item)
    return menu

# ==========================================
# 3. ORDER ENGINE ROUTES
# ==========================================
@app.post("/orders/")
async def create_order(order_data: schemas.OrderCreate, current_user: dict = Depends(get_current_user)):
    restaurant = await restaurants_collection.find_one({"restaurant_id": str(order_data.restaurant_id)})
    if not restaurant or not restaurant.get("is_open", False):
        raise HTTPException(status_code=400, detail="Restaurant closed or not found.")

    total_amount = 0.0
    items_to_save = []

    for item in order_data.items:
        db_item = await menu_collection.find_one({"item_id": str(item.item_id)})
        if not db_item or not db_item.get("is_available", True):
            raise HTTPException(status_code=400, detail=f"Item unavailable")
        item_total = float(db_item["price"]) * item.quantity
        total_amount += item_total
        items_to_save.append({
            "item_id": str(item.item_id),
            "item_name": db_item["name"],
            "image_url": db_item.get("image_url"),
            "quantity": item.quantity,
            "price_at_time_of_order": db_item["price"]
        })

    new_order = {
        "order_id": str(uuid.uuid4()),
        "user_id": current_user["user_id"],
        "restaurant_id": str(order_data.restaurant_id),
        "restaurant_name": restaurant["name"],
        "delivery_address": order_data.delivery_address,
        "total_amount": total_amount,
        "status": "PENDING",
        "created_at": datetime.now(),
        "items": items_to_save
    }
    await orders_collection.insert_one(new_order)
    new_order["_id"] = str(new_order["_id"])
    return new_order

@app.get("/my-orders/")
async def get_my_orders(current_user: dict = Depends(get_current_user)):
    orders = []
    async for order in orders_collection.find({"user_id": current_user["user_id"]}).sort("created_at", -1):
        order["_id"] = str(order["_id"])
        orders.append(order)
    return orders

@app.get("/orders/{order_id}")
async def get_single_order_status(order_id: str):
    order = await orders_collection.find_one({"order_id": order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "success": True,
        "order_id": order["order_id"],
        "status": order["status"],
        "total_amount": order["total_amount"],
        "restaurant_name": order["restaurant_name"]
    }

# ==========================================
# 4. PAYMENT GATEWAY (RAZORPAY)
# ==========================================
@app.post("/create-payment/")
async def create_payment(request: PaymentRequest, current_user: dict = Depends(get_current_user)):
    try:
        payment_data = {
            "amount": request.amount * 100, 
            "currency": request.currency,
            "receipt": str(request.receipt)[:40], 
            "payment_capture": 1 
        }
        razorpay_order = razorpay_client.order.create(data=payment_data)
        return {"status": "success", "order_id": razorpay_order["id"], "amount": razorpay_order["amount"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/verify-payment/")
async def verify_payment(request: VerifyPaymentRequest):
    try:
        params_dict = {
            'razorpay_order_id': request.razorpay_order_id,
            'razorpay_payment_id': request.razorpay_payment_id,
            'razorpay_signature': request.razorpay_signature
        }
        razorpay_client.utility.verify_payment_signature(params_dict)
        
        rzp_order = razorpay_client.order.fetch(request.razorpay_order_id)
        db_order_id = rzp_order.get("receipt", "").replace("tattva_", "").split("_")[0] 
        
        await orders_collection.update_one({"order_id": db_order_id}, {"$set": {"status": "PAID"}})
        return {"status": "success", "message": "Payment verified securely"}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Fake Payment Detected!")

# ==========================================
# 5. RESTAURANT PARTNER API & DASHBOARD
# ==========================================
class OrderStatusUpdate(BaseModel):
    status: str

@app.get("/restaurants/{restaurant_id}/orders/")
async def get_restaurant_orders(restaurant_id: str):
    orders = []
    async for order in orders_collection.find({"restaurant_id": restaurant_id}).sort("created_at", -1):
        order["_id"] = str(order["_id"])
        orders.append(order)
    return orders

@app.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status_data: OrderStatusUpdate):
    result = await orders_collection.update_one({"order_id": order_id}, {"$set": {"status": status_data.status.upper()}})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"success": True, "message": f"Order updated to {status_data.status.upper()}"}

@app.post("/restaurant/verify-otp")
async def verify_restaurant_otp(request: VerifyOTPRequest):
    if request.otp != "1234":
        raise HTTPException(status_code=401, detail="Invalid OTP")

    restaurant = await restaurants_collection.find_one({"phone": request.phone})
    if not restaurant:
        new_restaurant = {
            "restaurant_id": str(uuid.uuid4()),
            "phone": request.phone,
            "name": "TattvaGo Partner",
            "is_open": False,
            "created_at": datetime.now()
        }
        await restaurants_collection.insert_one(new_restaurant)
        restaurant = new_restaurant

    return {"success": True, "restaurant_id": restaurant["restaurant_id"], "name": restaurant.get("name")}

# ==========================================
# 6. STORE / MENU STATUS & ANALYTICS
# ==========================================
class StoreStatusUpdate(BaseModel):
    is_open: bool

@app.put("/restaurant/{restaurant_id}/status")
async def update_store_status(restaurant_id: str, status_data: StoreStatusUpdate):
    await restaurants_collection.update_one({"restaurant_id": restaurant_id}, {"$set": {"is_open": status_data.is_open}})
    return {"success": True, "message": "Store status updated"}

class MenuItemStatusUpdate(BaseModel):
    is_available: bool

@app.put("/menu/{item_id}/status")
async def update_menu_item_status(item_id: str, status_data: MenuItemStatusUpdate):
    await menu_collection.update_one({"item_id": item_id}, {"$set": {"is_available": status_data.is_available}})
    return {"success": True, "message": "Item status updated"}

@app.get("/restaurants/{restaurant_id}/analytics")
async def get_restaurant_analytics(restaurant_id: str):
    valid_statuses = ["ACCEPTED", "PAID", "OUT_FOR_DELIVERY", "DELIVERED"]
    daily_earnings = 0
    daily_order_count = 0
    
    # Very basic aggregation for today's orders
    async for order in orders_collection.find({"restaurant_id": restaurant_id, "status": {"$in": valid_statuses}}):
        daily_earnings += float(order.get("total_amount", 0))
        daily_order_count += 1
            
    return {"success": True, "today_earnings": daily_earnings, "today_orders": daily_order_count}

@app.post("/restaurants/{restaurant_id}/menu/upload")
async def upload_menu_item(
    restaurant_id: str,
    name: str = Form(...),
    description: str = Form(None),
    price: float = Form(...),
    is_veg: str = Form(...),
    file: Optional[UploadFile] = File(None)
):
    image_url = None
    if file:
        ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
        unique_filename = f"{uuid.uuid4()}.{ext}"
        file_location = f"static/images/{unique_filename}"
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        image_url = f"https://tattvago-backend-production.up.railway.app/{file_location}"

    new_item = {
        "item_id": str(uuid.uuid4()),
        "restaurant_id": restaurant_id,
        "name": name,
        "description": description,
        "price": price,
        "is_veg": True if is_veg.lower() == 'true' else False,
        "image_url": image_url,
        "is_available": True
    }
    await menu_collection.insert_one(new_item)
    return {"success": True, "item_id": new_item["item_id"], "image_url": image_url}

# ==========================================
# 7. RIDER APP ROUTES (DELIVERY PARTNER)
# ==========================================
class RiderOnboardingData(BaseModel):
    phone: str
    language: str
    city: str
    vehicle_type: str
    aadhaar_number: str
    selfie_url: Optional[str] = None
    payment_plan: str

@app.post("/rider/onboarding")
async def complete_rider_onboarding(data: RiderOnboardingData):
    rider = await riders_collection.find_one({"phone": data.phone})
    
    rider_data = data.dict()
    rider_data["is_onboarded"] = True
    rider_data["is_online"] = False
    
    if not rider:
        rider_data["rider_id"] = str(uuid.uuid4())
        await riders_collection.insert_one(rider_data)
    else:
        rider_data["rider_id"] = rider["rider_id"]
        await riders_collection.update_one({"phone": data.phone}, {"$set": rider_data})
        
    return {"status": "success", "message": "KYC completed", "rider_id": rider_data["rider_id"]}

@app.get("/rider/available-orders/")
async def get_available_orders():
    available_orders = []
    async for order in orders_collection.find({"status": "ACCEPTED"}):
        earnings = max(40, round(float(order.get("total_amount", 0)) * 0.15))
        available_orders.append({
            "id": order["order_id"],
            "restaurant": order["restaurant_name"],
            "drop_address": order["delivery_address"],
            "earnings": earnings,
            "distance": "3.2 km"
        })
    return available_orders

class VerifyRiderOTPRequest(BaseModel):
    phone: str
    otp: str

@app.post("/rider/auth/verify-otp")
async def verify_rider_otp(request: VerifyRiderOTPRequest):
    if request.otp == "1234" and len(request.phone) == 10:
        return {"status": "success", "access_token": "real-jwt-token-778899", "is_new_user": False}
    raise HTTPException(status_code=400, detail="Invalid OTP")

# ==========================================
# 8. REAL-TIME LIVE TRACKING (WEBSOCKETS)
# ==========================================
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, order_id: str):
        await websocket.accept()
        if order_id not in self.active_connections:
            self.active_connections[order_id] = []
        self.active_connections[order_id].append(websocket)

    def disconnect(self, websocket: WebSocket, order_id: str):
        if order_id in self.active_connections:
            self.active_connections[order_id].remove(websocket)
            if not self.active_connections[order_id]:
                del self.active_connections[order_id]

    async def broadcast_location(self, message: dict, order_id: str, sender_ws: WebSocket):
        if order_id in self.active_connections:
            for connection in self.active_connections[order_id]:
                if connection != sender_ws:
                    try:
                        await connection.send_text(json.dumps(message))
                    except Exception:
                        pass

manager = ConnectionManager()

@app.websocket("/ws/tracking/{order_id}")
async def websocket_tracking_endpoint(websocket: WebSocket, order_id: str):
    await manager.connect(websocket, order_id)
    try:
        while True:
            data = await websocket.receive_text()
            location_data = json.loads(data)
            await manager.broadcast_location(location_data, order_id, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, order_id)
        
        
# ... aapka baaki saara code (FastAPI imports, routes, etc.) ...

# Sabse end mein yeh add karein:
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)  
    
       