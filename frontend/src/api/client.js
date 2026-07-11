import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

// 文件上传用 multipart/form-data
const formClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'multipart/form-data' },
});

export const inferenceAPI = {
  predict: (file, modelId, task, tenantId = 'default') => {
    const fd = new FormData();
    fd.append('file', file);
    fd.append('model_id', modelId);
    fd.append('task', task);
    fd.append('tenant_id', tenantId);
    return formClient.post('/predict', fd);
  },
  predictJson: (data, tenantId = 'default') => {
    return client.post('/predict-json', { ...data, tenant_id: tenantId });
  }
};

export const modelsAPI = {
  list: () => client.get('/models'),
};

export const registryAPI = {
  list: (tenantId = 'default') => client.get(`/registry/models?tenant_id=${tenantId}`),
  register: (data, tenantId = 'default') => {
    const fd = new FormData();
    Object.keys(data).forEach(key => fd.append(key, data[key]));
    fd.append('tenant_id', tenantId);
    return formClient.post('/registry/models', fd);
  },
  updateStatus: (modelId, status, tenantId = 'default') => {
    const fd = new FormData();
    fd.append('status', status);
    fd.append('tenant_id', tenantId);
    return client.patch(`/registry/models/${modelId}/status`, fd);
  },
  delete: (modelId, tenantId = 'default') => client.delete(`/registry/models/${modelId}?tenant_id=${tenantId}`),
};

export const benchmarkAPI = {
  run: (file, modelId, task, numRequests, concurrency, tenantId = 'default') => {
    const fd = new FormData();
    fd.append('file', file);
    fd.append('model_id', modelId);
    fd.append('task', task);
    fd.append('num_requests', numRequests);
    fd.append('concurrency', concurrency);
    fd.append('tenant_id', tenantId);
    return formClient.post('/benchmark', fd, { timeout: 120000 });
  }
};