from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import Shipment
from src.core.fastnest.decorators import Controller, Get, Post, Put

@Controller("/api/shipments")
class ShipmentsController:
    
    @Get("/")
    def get_all_shipments(self, db: Session = Depends(get_db)):
        return db.query(Shipment).all()

    @Get("/{shipment_id}")
    def get_shipment(self, shipment_id: int, db: Session = Depends(get_db)):
        shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
        if not shipment:
            raise HTTPException(status_code=404, detail="Envío no encontrado")
        return shipment

    @Post("/")
    def create_shipment(self, body: dict, db: Session = Depends(get_db)):
        tracking_number = body.get("tracking_number")
        origin = body.get("origin")
        destination = body.get("destination")
        
        if not tracking_number or not origin or not destination:
            raise HTTPException(status_code=400, detail="Faltan campos requeridos (tracking_number, origin, destination)")
            
        new_shipment = Shipment(
            tracking_number=tracking_number,
            origin=origin,
            destination=destination
        )
        db.add(new_shipment)
        try:
            db.commit()
            db.refresh(new_shipment)
            return new_shipment
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail="Error creando envío o Tracking Number duplicado")

    @Put("/{shipment_id}/status")
    def update_shipment_status(self, shipment_id: int, body: dict, db: Session = Depends(get_db)):
        new_status = body.get("status")
        valid_statuses = ["PENDING", "IN_TRANSIT", "DELIVERED", "FAILED"]
        
        if new_status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Estado inválido. Debe ser uno de: {valid_statuses}")
            
        shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
        if not shipment:
            raise HTTPException(status_code=404, detail="Envío no encontrado para actualizar estado")
            
        shipment.status = new_status
        db.commit()
        db.refresh(shipment)
        return {
            "message": f"El ciclo de vida del envío ha avanzado a: {new_status}",
            "shipment": shipment
        }
