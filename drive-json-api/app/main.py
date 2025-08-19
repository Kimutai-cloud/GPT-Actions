import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from .config.settings import config
from .config.dependencies import initialize_dependencies, cleanup_dependencies
from .presentation.routes import health_router, json_router
from .presentation.middleware import logging_middleware, configure_cors, ngrok_middleware
from .presentation.exception_handlers import register_exception_handlers



logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    try:
        # Startup
        initialize_dependencies()
        logger.info("Application startup completed")
        yield
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        raise
    finally:
        # Shutdown
        cleanup_dependencies()
        logger.info("Application shutdown completed")


# Create FastAPI app
app = FastAPI(
    title="Google Drive JSON Manager",
    description="Secure API for managing JSON files in Google Drive",
    version="1.0.0",
    lifespan=lifespan
)

# Configure middleware
app.middleware("http")(logging_middleware)
app.middleware("http")(ngrok_middleware)
configure_cors(app, config)

# Register exception handlers
register_exception_handlers(app)

# Include routers
app.include_router(health_router)
app.include_router(json_router)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Google Drive JSON Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=config.host,
        port=config.port,
        log_level=config.log_level.lower(),
        reload=False
    )