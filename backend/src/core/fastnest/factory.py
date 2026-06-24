import inspect
from fastapi import FastAPI, APIRouter
from src.core.fastnest.interceptors import ResponseInterceptorRoute

class FastNestFactory:
    """
    Factory to parse Controller classes and register them into FastAPI.
    """
    @staticmethod
    def create(app: FastAPI, controllers: list, global_prefix: str = "") -> FastAPI:
        for controller_cls in controllers:
            prefix = getattr(controller_cls, "__fastnest_prefix__", "")
            full_prefix = f"{global_prefix}{prefix}"
            
            # Inyectamos el Interceptor de Respuestas nativo en el Router
            router = APIRouter(
                prefix=full_prefix, 
                tags=[controller_cls.__name__],
                route_class=ResponseInterceptorRoute
            )
            
            # Since FastAPI handles DI natively via Depends() in method signatures,
            # we will instantiate the controller class to get bound methods.
            # (Assuming controllers don't require complex constructor injections for this MVP,
            # or we rely on FastAPI Depends within the endpoints).
            controller_instance = controller_cls()
            
            # Get all bound methods of the instance
            for name, method in inspect.getmembers(controller_instance, predicate=inspect.ismethod):
                if hasattr(method.__func__, "__fastnest_method__"):
                    http_verb = getattr(method.__func__, "__fastnest_method__")
                    path = getattr(method.__func__, "__fastnest_path__")
                    
                    # Register bound method as an API route
                    router.add_api_route(
                        path=path,
                        endpoint=method,
                        methods=[http_verb]
                    )
            
            app.include_router(router)
            
        return app
