from fastapi import APIRouter
from .controllers import DriveController

# Create routers
health_router = APIRouter(tags=["Health"])
json_router = APIRouter(prefix="/json", tags=["JSON Files"])

# Health routes
health_router.add_api_route("/health", DriveController.health_check, methods=["GET"])

json_router.add_api_route("/default/info", DriveController.get_default_info, methods=["GET"])
json_router.add_api_route("/default", DriveController.get_default_training_data, methods=["GET"])
json_router.add_api_route("/default", DriveController.update_default_training_data, methods=["PUT"])

# JSON file routes
json_router.add_api_route("/{file_id}", DriveController.get_json_file, methods=["GET"])
json_router.add_api_route("/{file_id}", DriveController.update_json_file, methods=["PUT"])
json_router.add_api_route("", DriveController.create_json_file, methods=["POST"])

