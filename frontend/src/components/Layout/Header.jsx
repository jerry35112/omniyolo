import React from 'react';
import { Select, Tabs, Space } from 'antd';
import { ThunderboltOutlined } from '@ant-design/icons';

const { Option } = Select;

const Header = ({ tenantId, setTenantId, activeTab, setActiveTab }) => {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '24px', flexWrap: 'wrap' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <ThunderboltOutlined style={{ fontSize: '32px', color: '#00d4ff' }} />
        <span style={{ fontSize: '28px', fontWeight: 'bold', background: 'linear-gradient(90deg, #00d4ff, #7b2ffc)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          OmniYOLO
        </span>
        <span style={{ color: '#8892b0', fontSize: '14px', marginLeft: '12px', borderLeft: '1px solid #233', paddingLeft: '12px' }}>
          平台化管理
        </span>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <Space>
          <span style={{ color: '#8892b0' }}>租户:</span>
          <Select
            value={tenantId}
            style={{ width: 120, background: '#141b2d', color: '#fff' }}
            onChange={(value) => setTenantId(value)}
          >
            <Option value="default">默认</Option>
            <Option value="tenant1">租户A</Option>
            <Option value="tenant2">租户B</Option>
          </Select>
        </Space>
        <Tabs
          activeKey={activeTab}
          onChange={setActiveTab}
          items={[
            { label: '推理', key: 'inference' },
            { label: '模型管理', key: 'admin' }
          ]}
          style={{ color: '#ccd6f6' }}
        />
      </div>
    </div>
  );
};

export default Header;
