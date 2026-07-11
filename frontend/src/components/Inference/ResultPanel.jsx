import React from 'react';
import { Card, Statistic, Row, Col } from 'antd';

const ResultPanel = ({ results, latency }) => {
  if (!results) {
    return (
      <Card style={{ background: '#141b2d', borderColor: '#233', borderRadius: '16px', height: '100%' }}>
        <h3 style={{ color: '#ccd6f6', borderBottom: '1px solid #233', paddingBottom: '12px' }}>📊 检测结果</h3>
        <div style={{ color: '#495670', textAlign: 'center', marginTop: '40px' }}>
          <div style={{ fontSize: '48px' }}>🖼️</div>
          <p>上传图片查看推理效果</p>
        </div>
      </Card>
    );
  }

  return (
    <Card style={{ background: '#141b2d', borderColor: '#233', borderRadius: '16px', height: '100%' }}>
      <h3 style={{ color: '#ccd6f6', borderBottom: '1px solid #233', paddingBottom: '12px' }}>📊 检测结果</h3>
      <Row gutter={16}>
        <Col span={12}>
          <Statistic title={<span style={{ color: '#8892b0' }}>目标数量</span>} value={results.boxes.length} valueStyle={{ color: '#00d4ff' }} />
        </Col>
        <Col span={12}>
          <Statistic title={<span style={{ color: '#8892b0' }}>推理延迟</span>} value={latency} suffix="ms" valueStyle={{ color: '#64ffda' }} />
        </Col>
      </Row>
      <div style={{ marginTop: '16px', maxHeight: '360px', overflowY: 'auto' }}>
        {results.boxes.map((box, idx) => (
          <div key={idx} style={{ background: '#1a2335', padding: '10px', borderRadius: '8px', marginBottom: '8px', borderLeft: '4px solid #00d4ff' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', color: '#ccd6f6' }}>
              <span style={{ fontWeight: 'bold' }}>{results.class_names[idx]}</span>
              <span style={{ color: '#64ffda' }}>{(results.scores[idx] * 100).toFixed(1)}%</span>
            </div>
            <div style={{ fontSize: '12px', color: '#495670' }}>坐标: [{box.map(v => v.toFixed(2)).join(', ')}]</div>
          </div>
        ))}
      </div>
    </Card>
  );
};

export default ResultPanel;
