from database import SessionLocal
import models

def reset_and_setup_restaurant():
    db = SessionLocal()

    try:
        print("🧹 Purane data ki safai shuru ho rahi hai...")
        # Safe deletion order
        db.query(models.Order).delete()
        db.query(models.MenuItem).delete()
        db.query(models.Restaurant).delete()
        db.commit()
        print("✅ Saare purane records delete ho gaye!\n")

        # 1. Naya Restaurant Banate hain (Login Details ke sath)
        new_rest = models.Restaurant(
            name="TattvaGo NIT Hamirpur",
            address="Campus Main Gate, Hamirpur",
            phone="9876543210",         # 👈 Owner ka login number
            password="password123"      # 👈 Owner ka password
        )
        db.add(new_rest)
        db.commit()
        db.refresh(new_rest)

        print(f"🚀 NAYA RESTAURANT BAN GAYA!")
        print(f"👉 ASLI RESTAURANT ID: {new_rest.restaurant_id}\n")

        # 2. Menu Item add karna
        new_item = models.MenuItem(
            restaurant_id=new_rest.restaurant_id,
            name="Tattva Special Thali",
            description="Dal Makhani, Shahi Paneer, 4 Butter Roti, Rice",
            price=150.0,
            is_veg=True,
            is_available=True
        )
        db.add(new_item)
        db.commit()

        print("✅ Menu Item successfully add ho gaya!")
        
    except Exception as e:
        print("❌ Database Error:", e)
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_and_setup_restaurant()