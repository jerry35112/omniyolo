import os
import yaml
import importlib
from typing import Dict, Any, Callable, List, Tuple
from functools import lru_cache

class AdapterFactory:
    """声明式适配器工厂：从 YAML 配置文件动态生成适配器函数及降级链"""
    
    _config_cache: Dict[str, Dict] = {}
    _profile_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config", "model_profiles")
    
    @classmethod
    @lru_cache(maxsize=32)
    def load_profile(cls, profile_name: str) -> Dict[str, Any]:
        """加载 YAML 配置文件，支持缓存"""
        profile_path = os.path.join(cls._profile_dir, f"{profile_name}.yaml")
        if not os.path.exists(profile_path):
            raise FileNotFoundError(f"配置文件不存在: {profile_path}")
        
        with open(profile_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config
    
    @classmethod
    def get_postprocess_function(cls, profile_name: str) -> Callable:
        config = cls.load_profile(profile_name)
        model_config = config.get('model', {})
        pp_config = model_config.get('postprocess', {})
        
        module_path = pp_config.get('adapter_module')
        func_name = pp_config.get('adapter_function')
        
        if not module_path or not func_name:
            raise ValueError(f"配置文件 {profile_name} 缺少 adapter_module 或 adapter_function")
        
        module = importlib.import_module(module_path)
        func = getattr(module, func_name)
        if not callable(func):
            raise TypeError(f"{module_path}.{func_name} 不是可调用函数")
        
        return func
    
    @classmethod
    def get_class_names(cls, profile_name: str) -> list:
        config = cls.load_profile(profile_name)
        model_config = config.get('model', {})
        metadata = model_config.get('metadata', {})
        return metadata.get('class_names', [])
    
    @classmethod
    def get_default_weights(cls, profile_name: str) -> str:
        config = cls.load_profile(profile_name)
        model_config = config.get('model', {})
        return model_config.get('default_weights', "")
    
    @classmethod
    def get_fallback_chain(cls, profile_name: str) -> List[Tuple[Any, str]]:
        config = cls.load_profile(profile_name)
        fallback_config = config.get('model', {}).get('fallback', [])
        chain = []
        for item in fallback_config:
            backend_name = item.get('backend')
            weights = item.get('weights')
            if not backend_name or not weights:
                continue
            if backend_name.lower() == 'torch':
                from app.core.backends.torch_backend import TorchBackend
                backend_cls = TorchBackend
            elif backend_name.lower() == 'onnx':
                from app.core.backends.onnx_backend import ONNXBackend
                backend_cls = ONNXBackend
            else:
                continue
            chain.append((backend_cls, weights))
        return chain