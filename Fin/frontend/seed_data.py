from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend.models import Base, User, UserRole
import bcrypt
# from passlib.context import CryptContext

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Check if user exists
    user = db.query(User).filter(User.email == "admin@ibrac.com.br").first()
    if not user:
        print("Creating default admin user...")
        # hashed_password = pwd_context.hash("123456")
        hashed_password = bcrypt.hashpw("123456".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        db_user = User(
            email="admin@ibrac.com.br",
            hashed_password=hashed_password,
            role=UserRole.ADMIN
        )
        db.add(db_user)
        db.commit()
        print("User created: admin@ibrac.com.br")
    else:
        print("User already exists.")
    
    db.close()

if __name__ == "__main__":
    seed_db()
