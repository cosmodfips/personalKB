import os
import shutil
import sys

# Ensure app module can be imported
sys.path.append(os.getcwd())

from app.config import settings

def reset_all_data():
    print("⚠️  WARNING: This will DELETE ALL DATA (SQLite + Vector DB).")
    print("⚠️  操作警告：此操作将删除所有数据（SQLite 数据库 + 向量库）。")
    confirmation = input("Are you sure? Type 'yes' to confirm: ")
    
    if confirmation.lower() != 'yes':
        print("❌ Operation cancelled.")
        return

    # 1. Reset SQLite
    if os.path.exists(settings.DB_PATH):
        try:
            os.remove(settings.DB_PATH)
            print(f"✅ Deleted SQLite DB: {settings.DB_PATH}")
        except Exception as e:
            print(f"❌ Failed to delete SQLite DB: {e}")
    else:
        print(f"ℹ️  SQLite DB not found: {settings.DB_PATH}")

    # 2. Reset Vector DB (ChromaDB)
    if os.path.exists(settings.VECTOR_DB_PATH):
        try:
            # Check if it's a directory (ChromaDB persists as a dir)
            if os.path.isdir(settings.VECTOR_DB_PATH):
                shutil.rmtree(settings.VECTOR_DB_PATH)
            else:
                os.remove(settings.VECTOR_DB_PATH)
            print(f"✅ Deleted Vector DB: {settings.VECTOR_DB_PATH}")
        except Exception as e:
            print(f"❌ Failed to delete Vector DB: {e}")
    else:
        print(f"ℹ️  Vector DB not found: {settings.VECTOR_DB_PATH}")

    # 3. Re-initialize SQLite Tables
    print("\n🔄 Re-initializing Database Tables...")
    try:
        # Run the init_db script logic
        from sqlmodel import SQLModel
        from app.core.database import engine
        from app.models import domain # Import models to register them
        
        # Sync version of init_db is not readily available as a function, 
        # but we can try to run the async init script via subprocess or just let the app recreate it on startup.
        # However, for a clean reset, it's better to run the init script.
        
        # Let's run scripts/init_db.py
        import subprocess
        result = subprocess.run([sys.executable, "scripts/init_db.py"], capture_output=True, text=True)
        if result.returncode == 0:
             print("✅ Database tables re-created successfully.")
             print(result.stdout)
        else:
             print(f"❌ Failed to re-create tables: {result.stderr}")

    except Exception as e:
        print(f"❌ Error during re-initialization: {e}")

    print("\n✨ Reset Complete! You can now restart the server.")

if __name__ == "__main__":
    reset_all_data()
