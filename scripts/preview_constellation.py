"""Local, isolated preview: python -m scripts.preview_constellation"""
from fastapi import FastAPI

from backend.app.main import app as workbench, guided

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_api_route("/", guided)
app.mount("/", workbench)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8145, log_level="warning")
