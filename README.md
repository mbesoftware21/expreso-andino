# Expreso Andino - Prueba Técnica (Backend FastNest)

Este repositorio contiene la solución a la prueba técnica para Expreso Andino, implementando un monolito modular con el framework **FastNest** (construido sobre FastAPI), preparado para soportar el ciclo de vida logístico de nuestra empresa con una arquitectura lista para más de 50,000 envíos.

## Entregables de la Prueba

1.  **Código Fuente:** Backend implementado y funcional con Docker.
2.  **INFORME_EJECUTIVO.docx:** Resumen gerencial de 2 páginas con roadmap, estructuración de equipos, gestión de fallos y adopción de la propuesta hiperlocal de Enatega.
3.  **RESPUESTAS.md:** Documentación extensa con todas las justificaciones técnicas y estratégicas.
4.  **Este Archivo:** Documentación para probar los endpoints técnicos solicitados.

---

## 🚀 Requisitos Previos
*   Docker y Docker Compose instalados.
*   Cualquier cliente HTTP (cURL, Postman o Insomnia) o terminal bash para las interacciones.

## 🛠️ Instrucciones de Ejecución

1. Estando situado en la raíz del proyecto, levantar los servicios (Backend, PostgreSQL y Redis) en segundo plano:

```bash
docker compose up --build -d
```
> **Nota:** La primera vez puede tomar entre 10 a 30 segundos mientras se instalan las librerías de Python.

2. La API estará levantada de forma expuesta en su red local en el puerto seleccionado. Puede verificar en:
**`http://localhost:8001/api/shipments/`**

---

## 🧪 Pruebas Unitarias

El proyecto cuenta con un paquete de pruebas TDD automatizado en **Pytest**.
Para ejecutarlas, asegurándose de que primero el contenedor haya sido levantado, corra:

```bash
docker exec fastnest-backend pytest tests/test_shipments.py -v
```
Verá una suite con 5/5 PASSED validando la creación y todo el estado de vida logístico (`PENDING`, `IN_TRANSIT`, etc).

---

## 📦 Documentación de la API (Endpoints & cURL)

La API cuenta con un **Interceptor Global de Respuestas**, el cual garantiza que nuestro futuro Frontend React o Flutter siempre analice exactamente una misma estructura estándar de éxito `{"status": "success", "data": ... }` o `{"status": "error", "message": ... }`.

### 1. Crear un Envío (Shipment)
Crea un nuevo paquete para envío. El origen y destino son obligatorios, así como el peso. El estado inicial es siempre `PENDING`.

**Petición:**
```bash
curl -X POST http://localhost:8001/api/shipments/ \
-H "Content-Type: application/json" \
-d '{
  "tracking_number": "TRK-001234",
  "origin": "Bogota",
  "destination": "Medellin"
}'
```

**Respuesta Esperada (201 Created):**
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "tracking_number": "TRK-001234",
    "origin": "Bogota",
    "destination": "Medellin",
    "status": "PENDING",
    "created_at": "2025-06-24T04:17:14.827135",
    "updated_at": "2025-06-24T04:17:14.827135"
  }
}
```

### 2. Listar Todos los Envíos
Muestra todos los paquetes en el sistema de Expreso Andino (simulando el panel maestro del operario en React o Dashboard de Enatega Admin).

**Petición:**
```bash
curl -X GET http://localhost:8001/api/shipments/
```

**Respuesta Esperada (200 OK):**
```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "tracking_number": "TRK-001234",
      "origin": "Bogota",
      "destination": "Medellin",
      "status": "PENDING",
      "created_at": "2025-06-24T04:17:14.827135",
      "updated_at": "2025-06-24T04:17:14.827135"
    }
  ]
}
```

### 3. Actualizar Estado de un Envío (Tracking)
Avanza el estado del paquete simulando a un conductor presionando el estado en su App Movil. 
Los estados disponibles son `IN_TRANSIT`, `DELIVERED`, o `FAILED`. 
> *Constraint de Arquitectura:* Un envío solo puede actualizarse de estado secuencialmente (Un `PENDING` arrojará un error 400 si se intenta cruzar directamente a `DELIVERED` sin haber pasado a `IN_TRANSIT`).

**Petición:**
```bash
# Cambiar el envío ID 1 a "En Tránsito"
curl -X PUT http://localhost:8001/api/shipments/1/status \
-H "Content-Type: application/json" \
-d '{
  "status": "IN_TRANSIT"
}'
```

**Respuesta Esperada (200 OK):**
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "tracking_number": "TRK-001234",
    "origin": "Bogota",
    "destination": "Medellin",
    "status": "IN_TRANSIT",
    "created_at": "2025-06-24T04:17:14.827135",
    "updated_at": "2025-06-24T04:30:10.123456"
  }
}
```

---

## 🛑 Detener los Servicios
Cuando finalice la revisión de la prueba técnica, puede apagar los contenedores y limpiar los volúmenes o cachés huérfanos con:

```bash
docker compose down -v
```
