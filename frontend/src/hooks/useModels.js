import { useState, useEffect } from 'react';
import { modelsAPI } from '../api/client';

export const useModels = () => {
  const [modelList, setModelList] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const response = await modelsAPI.list();
      if (response.data && response.data.models) {
        setModelList(response.data.models);
      } else {
        setModelList([]);
      }
    } catch (error) {
      console.error('获取模型列表失败:', error);
      setModelList([
        { id: 'yolov8n', name: 'YOLOv8 Nano (PyTorch)', backend: 'pytorch', task: 'detect' },
        { id: 'yolov8n_onnx', name: 'YOLOv8 Nano (ONNX)', backend: 'onnx', task: 'detect' }
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchModels();
  }, []);

  return { modelList, loading, refetch: fetchModels };
};
