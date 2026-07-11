from app.models.registry import ModelRegistry

class RegistryService:
    def register_model(self, name, version, task, weights_path, backend, description):
        return ModelRegistry.register_model(name, version, task, weights_path, backend, description)
    
    def list_models(self, status):
        return ModelRegistry.list_models(status)
    
    def get_model(self, model_id):
        return ModelRegistry.get_model(model_id)
    
    def update_status(self, model_id, status):
        return ModelRegistry.update_status(model_id, status)
    
    def delete_model(self, model_id):
        return ModelRegistry.delete_model(model_id)