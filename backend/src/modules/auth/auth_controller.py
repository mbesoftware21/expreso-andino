from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import User
from src.core.auth_utils import create_access_token
from src.core.fastnest.decorators import Controller, Post

@Controller("/api/auth")
class AuthController:
    
    @Post("/login")
    def login(self, body: dict, db: Session = Depends(get_db)):
        email = body.get("email")
        password = body.get("password")
        
        # Get user
        user = db.query(User).filter(User.email == email, User.password == password).first()
        if not user:
            raise HTTPException(status_code=401, detail="Credenciales inválidas")
        
        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.full_name,
                "role": user.role
            }
        }

    @Post("/token")
    def get_token(self, body: dict, db: Session = Depends(get_db)):
        user_id = body.get("user_id")
        
        # Generar token simple con rol
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
             raise HTTPException(status_code=404, detail="Usuario no encontrado")

        token = create_access_token({
            "user_id": user.id,
            "role": user.role
        })
        
        return {"access_token": token, "token_type": "bearer"}
