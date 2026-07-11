import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Badge, Space, Switch, Popconfirm, message } from 'antd';
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import RegisterModal from './RegisterModal';
import { registryAPI } from '../../api/client';

const AdminPage = ({ tenantId }) => {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const response = await registryAPI.list(tenantId);
      if (response.data && response.data.models) {
        setModels(response.data.models);
      }
    } catch (error) {
      console.error('获取注册模型列表失败:', error);
      message.error('获取注册模型列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchModels();
  }, [tenantId]);

  const handleToggleStatus = async (modelId, currentStatus) => {
    const newStatus = currentStatus === 'active' ? 'inactive' : 'active';
    try {
      await registryAPI.updateStatus(modelId, newStatus, tenantId);
      message.success(`模型状态已更新为 ${newStatus}`);
      fetchModels();
    } catch (error) {
      console.error('更新状态失败:', error);
      message.error('更新状态失败');
    }
  };

  const handleDelete = async (modelId) => {
    try {
      await registryAPI.delete(modelId, tenantId);
      message.success('模型已删除');
      fetchModels();
    } catch (error) {
      console.error('删除模型失败:', error);
      message.error('删除模型失败');
    }
  };

  const columns = [
    { title: '模型ID', dataIndex: 'id', key: 'id' },
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '版本', dataIndex: 'version', key: 'version' },
    { title: '任务', dataIndex: 'task', key: 'task' },
    { title: '后端', dataIndex: 'backend', key: 'backend' },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Badge status={status === 'active' ? 'success' : 'error'} text={status === 'active' ? '激活' : '停用'} />
      )
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Switch
            checked={record.status === 'active'}
            onChange={() => handleToggleStatus(record.id, record.status)}
            checkedChildren="激活"
            unCheckedChildren="停用"
          />
          <Popconfirm title="确认删除" description="确定要删除此模型吗？" onConfirm={() => handleDelete(record.id)}>
            <Button type="text" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      )
    }
  ];

  return (
    <Card style={{ background: '#141b2d', borderColor: '#233', borderRadius: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
        <h3 style={{ color: '#ccd6f6' }}>已注册模型</h3>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalVisible(true)} style={{ background: '#7b2ffc', borderColor: '#7b2ffc' }}>
          注册新模型
        </Button>
      </div>
      <Table dataSource={models} rowKey="id" loading={loading} columns={columns} pagination={false} />
      <RegisterModal visible={modalVisible} onClose={() => setModalVisible(false)} onSuccess={fetchModels} tenantId={tenantId} />
    </Card>
  );
};

export default AdminPage;