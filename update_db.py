from database import engine
from sqlalchemy import text

def add_rating_columns():
    print("🚀 Connecting to PostgreSQL and updating 'orders' table...")
    
    # Raw SQL commands columns add karne ke liye
    query_food = text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS food_rating INTEGER DEFAULT 0;")
    query_delivery = text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS delivery_rating INTEGER DEFAULT 0;")
    
    with engine.connect() as conn:
        try:
            # Commands execute kar rahe hain
            conn.execute(query_food)
            conn.execute(query_delivery)
            conn.commit() # Changes save karne ke liye
            print("✅ Success: 'food_rating' and 'delivery_rating' columns added perfectly!")
        except Exception as e:
            print("❌ Error during database update:", str(e))

if __name__ == "__main__":
    add_rating_columns()