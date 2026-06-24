import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from main import app
from src.core.database import Base, get_db

# Mock DB: Usamos SQLite en memoria pura para que los tests corran rapidísimo y aislados
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Crear tablas mockeadas
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Inyectar nuestra DB mockeada a FastAPI
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_shipment_success():
    """TDD: Prueba de creación exitosa. Valida el interceptor Response."""
    response = client.post(
        "/api/shipments/",
        json={"tracking_number": "VOLCAN-001", "origin": "Cali", "destination": "Pasto"}
    )
    assert response.status_code == 200
    res_json = response.json()
    assert res_json["status"] == "success"
    assert res_json["data"]["tracking_number"] == "VOLCAN-001"
    assert res_json["data"]["status"] == "PENDING"

def test_create_shipment_missing_fields():
    """Prueba que los Filtros de Excepción devuelvan 'error' ante un Request Inválido."""
    response = client.post(
        "/api/shipments/",
        json={"tracking_number": "VOLCAN-002"} # Faltan origin y destination
    )
    assert response.status_code == 400
    res_json = response.json()
    assert res_json["status"] == "error"

def test_get_all_shipments():
    """TDD: Obtener listado forzando el Interceptor json-wrapper."""
    response = client.get("/api/shipments/")
    assert response.status_code == 200
    res_json = response.json()
    assert res_json["status"] == "success"
    assert isinstance(res_json["data"], list)
    assert len(res_json["data"]) >= 1

def test_update_shipment_lifecycle():
    """Prueba la validación del ciclo de vida y actualización."""
    # Obtenemos id=1 (Volcan-001)
    response = client.put(
        "/api/shipments/1/status",
        json={"status": "IN_TRANSIT"}
    )
    assert response.status_code == 200
    res_json = response.json()
    assert res_json["status"] == "success"
    assert res_json["data"]["shipment"]["status"] == "IN_TRANSIT"

def test_update_invalid_status():
    """Prueba el control de estados falsos."""
    response = client.put(
        "/api/shipments/1/status",
        json={"status": "ESTADO_FALSO"}
    )
    assert response.status_code == 400
    res_json = response.json()
    assert res_json["status"] == "error"
