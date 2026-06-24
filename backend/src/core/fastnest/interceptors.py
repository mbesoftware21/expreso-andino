import json
from typing import Callable
from fastapi import Request, Response
from fastapi.routing import APIRoute
from starlette.responses import JSONResponse

class ResponseInterceptorRoute(APIRoute):
    """
    Interceptor Global (Estilo NestJS):
    Intercepta las peticiones exitosas para estandarizar el formato 
    de salida a JSON, asegurando que todo tenga 'status' y 'data'.
    """
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()

        async def interceptor_handler(request: Request) -> Response:
            # 1. Dejar que la lógica del Controlador se ejecute primero
            response: Response = await original_route_handler(request)
            
            # 2. Si la respuesta es exitosa (200-299) y es de tipo JSON, la formateamos
            if isinstance(response, JSONResponse) and response.status_code < 400:
                raw_body = json.loads(response.body.decode())
                
                # Evitar doble envoltura si el controlador ya devolvió el formato
                if isinstance(raw_body, dict) and "data" in raw_body and "status" in raw_body:
                    return response

                # 3. Aplicar envoltura elegante del Interceptor
                formatted_body = {
                    "status": "success",
                    "data": raw_body
                }
                
                new_headers = dict(response.headers)
                if "content-length" in new_headers:
                    del new_headers["content-length"]
                
                return JSONResponse(
                    content=formatted_body,
                    status_code=response.status_code,
                    headers=new_headers
                )
                
            return response

        return interceptor_handler
