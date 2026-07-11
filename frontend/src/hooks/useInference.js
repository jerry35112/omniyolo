import { useState } from 'react';
import { inferenceAPI } from '../api/client';

export const useInference = (tenantId = 'default') => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [latency, setLatency] = useState(0);
  const [error, setError] = useState(null);

  const runInference = async (file, modelId, task) => {
    setLoading(true);
    setError(null);
    try {
      const response = await inferenceAPI.predict(file, modelId, task, tenantId);
      if (response.data.code === 0) {
        setResults(response.data.data);
        setLatency(response.data.metadata.total_latency_ms);
        return { success: true, data: response.data };
      } else {
        const msg = response.data.message || '推理失败';
        setError(msg);
        return { success: false, error: msg };
      }
    } catch (err) {
      const msg = err.response?.data?.detail || '网络错误';
      setError(msg);
      return { success: false, error: msg };
    } finally {
      setLoading(false);
    }
  };

  const clearResults = () => {
    setResults(null);
    setLatency(0);
    setError(null);
  };

  return { loading, results, latency, error, runInference, clearResults };
};
