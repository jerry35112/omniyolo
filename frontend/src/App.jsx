import React, { useState } from 'react';
import { ConfigProvider } from 'antd';
import Header from './components/Layout/Header';
import InferencePage from './components/Inference/InferencePage';
import AdminPage from './components/Admin/AdminPage';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('inference');
  const [tenantId, setTenantId] = useState('default');

  return (
    <ConfigProvider theme={{ token: { colorPrimary: '#00d4ff' } }}>
      <div style={{ minHeight: '100vh', background: '#0a0f1e', padding: '24px' }}>
        <Header tenantId={tenantId} setTenantId={setTenantId} activeTab={activeTab} setActiveTab={setActiveTab} />
        {activeTab === 'inference' ? (
          <InferencePage tenantId={tenantId} />
        ) : (
          <AdminPage tenantId={tenantId} />
        )}
      </div>
    </ConfigProvider>
  );
}

export default App;