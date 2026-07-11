import React from 'react';
import { Modal, Form, Input, Select, Button, message } from 'antd';
import { registryAPI } from '../../api/client';

const { Option } = Select;

const RegisterModal = ({ visible, onClose, onSuccess, tenantId }) => {
  const [form] = Form.useForm();

  const handleSubmit = async (values) => {
    try {
      const response = await registryAPI.register(values, tenantId);
      if (response.data.code === 0) {
        message.success('模型注册成功');
        onClose();
        form.resetFields();
        onSuccess();
      } else {
        message.error(`注册失败: ${response.data.message}`);
      }
    } catch (error) {
      console.error('注册模型失败:', error);
      message.error(error.response?.data?.detail || '注册模型失败');
    }
  };

  return (
    <Modal title="注册新模型" open={visible} onCancel={onClose} footer={null} width={600}>
      <Form form={form} onFinish={handleSubmit} layout="vertical" style={{ marginTop: 16 }}>
        <Form.Item label="模型名称" name="name" rules={[{ required: true, message: '请输入模型名称' }]}>
          <Input placeholder="例如: yolov8" />
        </Form.Item>
        <Form.Item label="版本" name="version" rules={[{ required: true, message: '请输入版本' }]}>
          <Input placeholder="例如: v8" />
        </Form.Item>
        <Form.Item label="任务类型" name="task" rules={[{ required: true, message: '请选择任务' }]}>
          <Select>
            <Option value="detect">检测</Option>
            <Option value="segment">分割</Option>
            <Option value="pose">姿态估计</Option>
            <Option value="obb">旋转框</Option>
          </Select>
        </Form.Item>
        <Form.Item label="权重路径" name="weights_path" rules={[{ required: true, message: '请输入权重文件路径' }]}>
          <Input placeholder="例如: yolov8n.pt" />
        </Form.Item>
        <Form.Item label="后端" name="backend" initialValue="auto">
          <Select>
            <Option value="auto">自动</Option>
            <Option value="pytorch">PyTorch</Option>
            <Option value="onnx">ONNX</Option>
          </Select>
        </Form.Item>
        <Form.Item label="描述" name="description">
          <Input.TextArea placeholder="可选描述信息" />
        </Form.Item>
        <Form.Item>
          <Button type="primary" htmlType="submit" style={{ background: '#7b2ffc', borderColor: '#7b2ffc' }}>注册</Button>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default RegisterModal;