import React, { useState } from 'react';
import { Modal, Button, Upload, InputNumber, Row, Col, Space, Tag, Alert, Table, message } from 'antd';
import { InboxOutlined } from '@ant-design/icons';
import { benchmarkAPI } from '../../api/client';

const BenchmarkModal = ({ visible, onClose, modelId, task, tenantId = 'default' }) => {
  const [image, setImage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [params, setParams] = useState({ numRequests: 100, concurrency: 10 });

  const handleRun = async () => {
    if (!image) {
      message.warning('请选择一张测试图片');
      return;
    }
    setLoading(true);
    setResult(null);
    try {
      const response = await benchmarkAPI.run(
        image,
        modelId,
        task,
        params.numRequests,
        params.concurrency,
        tenantId
      );
      if (response.data.success) {
        setResult(response.data);
        message.success('基准测试完成');
      } else {
        message.error('基准测试失败: ' + (response.data.message || '未知错误'));
      }
    } catch (error) {
      console.error('Benchmark error:', error);
      message.error('基准测试请求失败');
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { title: '指标', dataIndex: 'metric', key: 'metric' },
    { title: '值', dataIndex: 'value', key: 'value' },
  ];

  const dataSource = result ? [
    { key: '1', metric: '总请求数', value: result.total_requests },
    { key: '2', metric: '成功数', value: result.success_count },
    { key: '3', metric: '失败数', value: result.failure_count },
    { key: '4', metric: '吞吐量 (QPS)', value: result.qps.toFixed(2) },
    { key: '5', metric: 'P50 延迟 (ms)', value: result.p50.toFixed(2) },
    { key: '6', metric: 'P95 延迟 (ms)', value: result.p95.toFixed(2) },
    { key: '7', metric: 'P99 延迟 (ms)', value: result.p99.toFixed(2) },
  ] : [];

  return (
    <Modal
      title="性能基准测试"
      open={visible}
      onCancel={() => { onClose(); setResult(null); setImage(null); }}
      footer={null}
      width={800}
      style={{ top: 20 }}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <div>
          <div style={{ color: '#ccd6f6', marginBottom: 8 }}>选择测试图片（用于重复推理）</div>
          <Upload
            beforeUpload={(file) => {
              setImage(file);
              return false;
            }}
            showUploadList={false}
            accept="image/*"
          >
            <Button icon={<InboxOutlined />}>选择图片</Button>
          </Upload>
          {image && <Tag color="blue" style={{ marginLeft: 8 }}>{image.name}</Tag>}
        </div>
        <div>
          <Row gutter={16}>
            <Col span={12}>
              <div style={{ color: '#ccd6f6' }}>并发数</div>
              <InputNumber
                min={1}
                max={50}
                value={params.concurrency}
                onChange={(val) => setParams({ ...params, concurrency: val || 1 })}
                style={{ width: '100%' }}
              />
            </Col>
            <Col span={12}>
              <div style={{ color: '#ccd6f6' }}>总请求数</div>
              <InputNumber
                min={10}
                max={1000}
                value={params.numRequests}
                onChange={(val) => setParams({ ...params, numRequests: val || 10 })}
                style={{ width: '100%' }}
              />
            </Col>
          </Row>
        </div>
        <Button
          type="primary"
          onClick={handleRun}
          loading={loading}
          disabled={!image}
          style={{ background: '#7b2ffc', borderColor: '#7b2ffc' }}
        >
          开始测试
        </Button>

        {result && (
          <>
            <Alert
              message="测试完成"
              description={`成功 ${result.success_count} / 总 ${result.total_requests}，失败 ${result.failure_count}`}
              type="info"
              showIcon
            />
            <Table columns={columns} dataSource={dataSource} pagination={false} size="small" bordered />
            {result.errors.length > 0 && (
              <div>
                <div style={{ color: '#ff4d4f' }}>错误详情：</div>
                <ul style={{ color: '#ff4d4f' }}>
                  {result.errors.slice(0, 5).map((e, idx) => <li key={idx}>{e}</li>)}
                  {result.errors.length > 5 && <li>... 还有 {result.errors.length - 5} 个错误</li>}
                </ul>
              </div>
            )}
          </>
        )}
      </Space>
    </Modal>
  );
};

export default BenchmarkModal;