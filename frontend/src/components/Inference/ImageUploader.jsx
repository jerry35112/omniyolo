import React from 'react';
import { Upload } from 'antd';
import { InboxOutlined } from '@ant-design/icons';

const { Dragger } = Upload;

const ImageUploader = ({ onUpload }) => {
  const handleBeforeUpload = (file) => {
    onUpload(file);
    return false;
  };

  return (
    <Dragger
      name="file"
      multiple={false}
      beforeUpload={handleBeforeUpload}
      showUploadList={false}
      style={{ background: 'transparent', borderColor: '#233' }}
    >
      <p className="ant-upload-drag-icon">
        <InboxOutlined style={{ color: '#00d4ff' }} />
      </p>
      <p style={{ color: '#ccd6f6' }}>点击或拖拽上传图片</p>
      <p style={{ color: '#495670' }}>支持 JPG / PNG / WebP</p>
    </Dragger>
  );
};

export default ImageUploader;