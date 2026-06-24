from fastapi import HTTPException, Depends
from src.core.auth_utils import get_current_user

def RequireRole(allowed_roles: list):
    """
    Simulates @UseGuards(RolesGuard) in NestJS.
    Usage: user_context = Depends(RequireRole(['Admin', 'Operario', 'Repartidor']))
    """
    def role_checker(payload: dict = Depends(get_current_user)):
        role = payload.get("role")
        if role not in allowed_roles:
            raise HTTPException(
                status_code=403, 
                detail=f"Permiso denegado. Se requiere uno de los roles: {allowed_roles}"
            )
        return payload
    return role_checker
