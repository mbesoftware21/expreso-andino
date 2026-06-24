from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from src.core.fastnest.factory import FastNestFactory
from src.modules.auth.auth_controller import AuthController
from src.modules.shipments.shipments_controller import ShipmentsController

app = FastAPI(title="FastNest SaaS MVP")

# --- Global Exception Filters (Estilo NestJS) ---
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail},
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"status": "error", "message": "Datos de entrada inválidos", "errors": exc.errors()},
    )
# ------------------------------------------------

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Controllers via our Custom Factory
FastNestFactory.create(
    app, 
    controllers=[AuthController, ShipmentsController]
)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "FastNest is alive"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
