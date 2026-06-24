def Controller(prefix: str = ""):
    """Decorator to mark a class as a FastNest controller."""
    def wrapper(cls):
        setattr(cls, "__fastnest_prefix__", prefix)
        return cls
    return wrapper

def Get(path: str = ""):
    """Decorator to mark a method as a GET endpoint."""
    def wrapper(func):
        setattr(func, "__fastnest_method__", "GET")
        setattr(func, "__fastnest_path__", path)
        return func
    return wrapper

def Post(path: str = ""):
    """Decorator to mark a method as a POST endpoint."""
    def wrapper(func):
        setattr(func, "__fastnest_method__", "POST")
        setattr(func, "__fastnest_path__", path)
        return func
    return wrapper

def Put(path: str = ""):
    def wrapper(func):
        setattr(func, "__fastnest_method__", "PUT")
        setattr(func, "__fastnest_path__", path)
        return func
    return wrapper

def Delete(path: str = ""):
    def wrapper(func):
        setattr(func, "__fastnest_method__", "DELETE")
        setattr(func, "__fastnest_path__", path)
        return func
    return wrapper
