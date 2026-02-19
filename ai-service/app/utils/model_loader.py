from typing import Dict, Any, Optional
import logging
import os

logger = logging.getLogger(__name__)


class ModelLoader:
    """Utility class for loading and managing ML models"""
    
    def __init__(self, models_dir: str = "ml_models"):
        self.models_dir = models_dir
        self.loaded_models: Dict[str, Any] = {}
        self.model_configs: Dict[str, Dict] = {}
    
    def load_model(self, model_name: str, model_type: str = "sklearn") -> Optional[Any]:
        """Load a model by name and type"""
        if model_name in self.loaded_models:
            return self.loaded_models[model_name]
        
        model_path = os.path.join(self.models_dir, model_name)
        
        try:
            if model_type == "sklearn":
                model = self._load_sklearn_model(model_path)
            elif model_type == "tensorflow":
                model = self._load_tensorflow_model(model_path)
            elif model_type == "pytorch":
                model = self._load_pytorch_model(model_path)
            else:
                logger.error(f"Unknown model type: {model_type}")
                return None
            
            if model:
                self.loaded_models[model_name] = model
                logger.info(f"Successfully loaded model: {model_name}")
            
            return model
            
        except Exception as e:
            logger.error(f"Error loading model {model_name}: {str(e)}")
            return None
    
    def _load_sklearn_model(self, model_path: str) -> Optional[Any]:
        """Load a scikit-learn model"""
        try:
            import joblib
            
            if os.path.exists(f"{model_path}.joblib"):
                return joblib.load(f"{model_path}.joblib")
            elif os.path.exists(f"{model_path}.pkl"):
                import pickle
                with open(f"{model_path}.pkl", "rb") as f:
                    return pickle.load(f)
            else:
                logger.warning(f"sklearn model not found at {model_path}")
                return None
                
        except ImportError:
            logger.warning("joblib not available, cannot load sklearn models")
            return None
    
    def _load_tensorflow_model(self, model_path: str) -> Optional[Any]:
        """Load a TensorFlow/Keras model"""
        try:
            import tensorflow as tf
            
            if os.path.exists(model_path):
                return tf.keras.models.load_model(model_path)
            elif os.path.exists(f"{model_path}.h5"):
                return tf.keras.models.load_model(f"{model_path}.h5")
            else:
                logger.warning(f"TensorFlow model not found at {model_path}")
                return None
                
        except ImportError:
            logger.warning("TensorFlow not available")
            return None
    
    def _load_pytorch_model(self, model_path: str) -> Optional[Any]:
        """Load a PyTorch model"""
        try:
            import torch
            
            if os.path.exists(f"{model_path}.pt"):
                return torch.load(f"{model_path}.pt", map_location="cpu")
            elif os.path.exists(f"{model_path}.pth"):
                return torch.load(f"{model_path}.pth", map_location="cpu")
            else:
                logger.warning(f"PyTorch model not found at {model_path}")
                return None
                
        except ImportError:
            logger.warning("PyTorch not available")
            return None
    
    def get_model(self, model_name: str) -> Optional[Any]:
        """Get a loaded model by name"""
        return self.loaded_models.get(model_name)
    
    def unload_model(self, model_name: str) -> bool:
        """Unload a model to free memory"""
        if model_name in self.loaded_models:
            del self.loaded_models[model_name]
            logger.info(f"Unloaded model: {model_name}")
            return True
        return False
    
    def get_loaded_models(self) -> list:
        """Get list of currently loaded models"""
        return list(self.loaded_models.keys())
    
    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a model"""
        if model_name not in self.loaded_models:
            return {"error": "Model not loaded"}
        
        model = self.loaded_models[model_name]
        info = {
            "name": model_name,
            "type": type(model).__name__,
            "loaded": True
        }
        
        # Add model-specific info
        if hasattr(model, "get_params"):
            info["params"] = model.get_params()
        
        if hasattr(model, "summary"):
            info["has_summary"] = True
        
        return info


# Global model loader instance
model_loader = ModelLoader()


def get_model_loader() -> ModelLoader:
    """Get the global model loader instance"""
    return model_loader
