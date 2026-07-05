from database import engine
from sqlalchemy import text

def add_login_columns():
    print("🚀 Connecting to PostgreSQL and updating 'restaurants' table...")
    
    # Naye columns add karne ki SQL query
    query_phone = text("ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS phone VARCHAR UNIQUE;")
    query_password = text("ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS password VARCHAR;")
    
    with engine.connect() as conn:
        try:
            conn.execute(query_phone)
            conn.execute(query_password)
            conn.commit()
            print("✅ Success: 'phone' and 'password' columns added perfectly!")
        except Exception as e:
            print("❌ Error during database update:", str(e))

if __name__ == "__main__":
    add_login_columns()