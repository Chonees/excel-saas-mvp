from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Use SQLite for local development
SQLALCHEMY_DATABASE_URL = "sqlite:///./excel_saas.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}  # Needed for SQLite
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create all tables
def init_db():
    from . import models_local as models
    Base.metadata.create_all(bind=engine)
    
    # Add default data
    db = SessionLocal()
    try:
        from .models_local import Tenant, User
        from .services.auth import get_password_hash
        import uuid
        
        # Check if default tenant exists
        default_tenant = db.query(Tenant).filter(Tenant.name == "Demo Company").first()
        if not default_tenant:
            default_tenant = Tenant(
                id=str(uuid.uuid4()),
                name="Demo Company",
                domain="demo.localhost"
            )
            db.add(default_tenant)
            db.commit()
        
        # Check if admin user exists
        admin_user = db.query(User).filter(User.email == "admin@demo.com").first()
        if not admin_user:
            admin_user = User(
                id=str(uuid.uuid4()),
                tenant_id=default_tenant.id,
                email="admin@demo.com",
                hashed_password=get_password_hash("admin123"),
                full_name="Admin User",
                is_admin=True
            )
            db.add(admin_user)
            db.commit()
    finally:
        db.close()
