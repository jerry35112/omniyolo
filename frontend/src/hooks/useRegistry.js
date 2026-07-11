import { useState, useEffect } from 'react';
import { registryAPI } from '../api/client';

export const useRegistry = (tenantId = 'default') => {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const response = await registryAPI.list(tenantId);
      if (response.data && response.data.models) {
        setModels(response.data.models);
      } else {
        setModels([]);
      }
    } catch (error) {
      console.error('获取注册模型列表失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const register = async (data) => {
    try {
      const response = await registryAPI.register(data, tenantId);
      if (response.data.code === 0) {
        await fetchModels();
        return { success: true };
      } else {
        return { success: false, error: response.data.message };
      }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || '注册失败' };
    }
  };

  const updateStatus = async (modelId, status) => {
    try {
      await registryAPI.updateStatus(modelId, status, tenantId);
      await fetchModels();
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || '更新状态失败' };
    }
  };

  const deleteModel = async (modelId) => {
    try {
      await registryAPI.delete(modelId, tenantId);
      await fetchModels();
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || '删除失败' };
    }
  };

  useEffect(() => {
    fetchModels();
  }, [tenantId]);

  return { models, loading, fetchModels, register, updateStatus, deleteModel };
};