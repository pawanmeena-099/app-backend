from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext

# Security configurations (Production mein ise .env file mein rakhte hain)
SECRET_KEY = "tattvago_super_secret_key_for_development" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # Token valid for 7 days

# Password hashing context setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 1. Plain password aur database ke hashed password ko compare karne ke liye
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# 2. Naye password ko encrypt (hash) karne ke liye
def get_password_hash(password):
    return pwd_context.hash(password)

# 3. Login successful hone par JWT Token generate karne ke liye
def create_access_token(data: dict):
    to_encode = data.copy()
    # Updated to use the recommended timezone-aware datetime
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt