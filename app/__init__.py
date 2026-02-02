__version__ = '0.1.1'

from fastapi import FastAPI
from .routers.v1.cloud_agent import router as sentiment_cloud_agent

from fastapi.responses import JSONResponse
from .modules.error_logger import configure_error_logger

configure_error_logger()

app = FastAPI(
    title="Invest - Dashboard - Service",
    version=__version__,
    # docs_url=None,
    # redoc_url=None,
    # openapi_url=None
)

# Healthcheck route
@app.get("/health", tags=["Health"])
async def healthcheck():
    return JSONResponse(content={"status": "ok"})


app.include_router(sentiment_cloud_agent)
