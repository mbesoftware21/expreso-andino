import sys
import os

# Inyectar la raíz del proyecto (/app) al path de Python
# para que `from main import app` funcione dentro de los tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
