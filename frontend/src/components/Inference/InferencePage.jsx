import React, { useState, useRef, useEffect } from 'react';
import { Card, Row, Col, Spin, Select, Space, Button, message } from 'antd';
import { SwapOutlined, ApiOutlined, ExperimentOutlined } from '@ant-design/icons';
import ImageUploader from './ImageUploader';
import ResultPanel from './ResultPanel';
import BenchmarkModal from '../Benchmark/BenchmarkModal';
import { drawDetect, drawSegMask, drawPose, drawOBB } from '../../utils/canvas';
import { inferenceAPI, modelsAPI } from '../../api/client';

const { Option } = Select;

const InferencePage = ({ tenantId }) => {
  const [imageUrl, setImageUrl] = useState(null);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [latency, setLatency] = useState(0);
  const [modelId, setModelId] = useState('yolov8n');
  const [backend, setBackend] = useState('pytorch');
  const [task, setTask] = useState('detect');
  const [modelVersion, setModelVersion] = useState('v8');
  const [modelList, setModelList] = useState([]);
  const [benchmarkVisible, setBenchmarkVisible] = useState(false);
  const canvasRef = useRef(null);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await modelsAPI.list();
        if (response.data && response.data.models) {
          setModelList(response.data.models);
          const exists = response.data.models.some(m => m.id === modelId);
          if (!exists && response.data.models.length > 0) {
            setModelId(response.data.models[0].id);
          }
        }
      } catch (error) {
        console.error('获取模型列表失败:', error);
        setModelList([
          { id: 'yolov8n', name: 'YOLOv8 Nano (PyTorch)', backend: 'pytorch', task: 'detect' },
          { id: 'yolov8n_onnx', name: 'YOLOv8 Nano (ONNX)', backend: 'onnx', task: 'detect' }
        ]);
      }
    };
    fetchModels();
  }, []);

  useEffect(() => {
    if (imageUrl && results) {
      drawResults(results);
    }
  }, [imageUrl, results]);

  const handleUpload = async (file) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => setImageUrl(reader.result);

    const selectedModel = modelList.find(m => m.id === modelId);
    let actualModelId = modelId;
    if (selectedModel && selectedModel.id === 'yolov8n' && backend === 'onnx') {
      actualModelId = 'yolov8n_onnx';
    }

    setLoading(true);
    try {
      const response = await inferenceAPI.predict(file, actualModelId, task, tenantId);
      if (response.data.code === 0) {
        setResults(response.data.data);
        setLatency(response.data.metadata.total_latency_ms);
        setModelVersion(response.data.metadata.model_version);
        message.success(`${response.data.metadata.model_version} 推理完成！耗时 ${response.data.metadata.total_latency_ms} ms`);
      } else {
        message.error(`推理失败 (${response.data.code}): ${response.data.message}`);
        setResults(null);
      }
    } catch (error) {
      message.error('连接后端失败，请确保服务已启动！');
      console.error(error);
      setResults(null);
    } finally {
      setLoading(false);
    }
  };

  const drawResults = (data) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const img = new Image();
    img.src = imageUrl;
    img.crossOrigin = 'anonymous';

    img.onload = () => {
      canvas.width = img.width;
      canvas.height = img.height;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0);

      if (!data || !data.boxes) return;

      if (task === 'pose') {
        if (data.masks) data.masks.forEach(kps => drawPose(ctx, kps, img.width, img.height));
        data.boxes.forEach((box, idx) => {
          drawDetect(ctx, box, img.width, img.height, data.class_names[idx], data.scores[idx], '#ffaa00');
        });
      } else if (task === 'segment') {
        if (data.masks) data.masks.forEach(seg => drawSegMask(ctx, seg, img.width, img.height));
        data.boxes.forEach((box, idx) => {
          drawDetect(ctx, box, img.width, img.height, data.class_names[idx], data.scores[idx]);
        });
      } else if (task === 'obb') {
        if (data.masks) data.masks.forEach(obb => drawOBB(ctx, obb, img.width, img.height));
        data.boxes.forEach((box, idx) => {
          drawDetect(ctx, box, img.width, img.height, data.class_names[idx], data.scores[idx], '#ff6b6b');
        });
      } else {
        data.boxes.forEach((box, idx) => {
          drawDetect(ctx, box, img.width, img.height, data.class_names[idx], data.scores[idx]);
        });
      }
    };
  };

  const selectedModel = modelList.find(m => m.id === modelId);
  const showBackendSwitch = selectedModel && (selectedModel.id === 'yolov8n' || selectedModel.id === 'yolov8n_onnx');

  return (
    <>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px', flexWrap: 'wrap' }}>
        <Space>
          <SwapOutlined style={{ color: '#00d4ff' }} />
          <Select value={modelId} style={{ width: 220, background: '#141b2d', color: '#fff' }} onChange={setModelId}>
            {modelList.map(m => <Option key={m.id} value={m.id}>{m.name}</Option>)}
          </Select>
        </Space>
        {showBackendSwitch && (
          <Space>
            <ApiOutlined style={{ color: '#64ffda' }} />
            <Select value={backend} style={{ width: 120, background: '#141b2d', color: '#fff' }} onChange={setBackend}>
              <Option value="pytorch">🔥 PyTorch</Option>
              <Option value="onnx">⚡ ONNX</Option>
            </Select>
          </Space>
        )}
        <Space>
          <Select value={task} style={{ width: 120, background: '#141b2d', color: '#fff' }} onChange={setTask}>
            <Option value="detect">🎯 检测</Option>
            <Option value="segment">🧩 分割</Option>
            <Option value="pose">🧍 姿态估计</Option>
            <Option value="obb">🔄 旋转框</Option>
          </Select>
        </Space>
        <div style={{ color: '#64ffda', fontSize: '14px', background: '#1a2335', padding: '4px 12px', borderRadius: '20px' }}>
          当前: {modelVersion}
        </div>
        <Button
          type="primary"
          icon={<ExperimentOutlined />}
          onClick={() => setBenchmarkVisible(true)}
          style={{ background: '#7b2ffc', borderColor: '#7b2ffc' }}
        >
          性能测试
        </Button>
      </div>

      <Row gutter={[24, 24]}>
        <Col span={16}>
          <Card style={{ background: '#141b2d', borderColor: '#233', borderRadius: '16px' }}>
            <ImageUploader onUpload={handleUpload} />
            <div style={{ marginTop: '20px', position: 'relative', display: 'flex', justifyContent: 'center', background: '#0d1117', borderRadius: '12px', minHeight: '400px', alignItems: 'center' }}>
              {loading && <Spin size="large" tip="推理中..." style={{ position: 'absolute', zIndex: 10 }} />}
              {imageUrl ? (
                <canvas ref={canvasRef} style={{ maxWidth: '100%', maxHeight: '600px', borderRadius: '8px' }} />
              ) : (
                <div style={{ color: '#495670', padding: '40px' }}>等待上传图片...</div>
              )}
            </div>
          </Card>
        </Col>
        <Col span={8}>
          <ResultPanel results={results} latency={latency} />
        </Col>
      </Row>

      <BenchmarkModal
        visible={benchmarkVisible}
        onClose={() => setBenchmarkVisible(false)}
        modelId={modelId}
        task={task}
        tenantId={tenantId}
      />
    </>
  );
};

export default InferencePage;