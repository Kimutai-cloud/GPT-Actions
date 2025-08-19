import time
import logging
from fastapi import Request, Response
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)


async def logging_middleware(request: Request, call_next):
    """Log all requests with timing"""
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Log response with timing
    process_time = time.time() - start_time
    logger.info(
        f"Response: {response.status_code} in {process_time:.4f}s"
    )
    
    return response

async def ngrok_middleware(request: Request, call_next):
    """Handle ngrok specific headers"""
    # Add ngrok bypass header
    if "ngrok" in str(request.url):
        request.headers.__dict__['_list'].append(
            (b'ngrok-skip-browser-warning', b'true')
        )
    
    response = await call_next(request)
    
    # Add CORS headers for ngrok
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response



def configure_cors(app, config):
    """Configure CORS middleware"""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["*"],
    )