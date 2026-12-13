"""Permite subir a API com: python -m locadora"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("locadora.main:criar_app", factory=True, host="127.0.0.1", port=8080)
