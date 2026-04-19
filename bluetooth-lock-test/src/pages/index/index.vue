<template>
  <view class="container">
    <view class="header">
      <text class="title">蓝牙锁产测程序</text>
    </view>
    
    <view class="content">
      <view class="status-section">
        <text class="status-title">设备状态</text>
        <view class="status-item">
          <text class="status-label">蓝牙状态:</text>
          <text class="status-value">{{ bluetoothStatus }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">连接状态:</text>
          <text class="status-value">{{ connectionStatus }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">设备MAC:</text>
          <text class="status-value">{{ deviceMac }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">设备SN:</text>
          <text class="status-value">{{ deviceSn }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">固件版本:</text>
          <text class="status-value">{{ firmwareVersion }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">硬件版本:</text>
          <text class="status-value">{{ hardwareVersion }}</text>
        </view>
        <view class="status-item">
          <text class="status-label">电池电量:</text>
          <text class="status-value">{{ batteryLevel }}%</text>
        </view>
      </view>
      
      <view class="button-section">
        <button class="btn" @click="initBluetooth" :disabled="isScanning">
          {{ isScanning ? '初始化中...' : '初始化蓝牙' }}
        </button>
        <button class="btn" @click="scanDevices" :disabled="isScanning">
          {{ isScanning ? '搜索中...' : '搜索设备' }}
        </button>
        <button class="btn" @click="connectDevice" :disabled="!hasDevice || isConnecting">
          {{ isConnecting ? '连接中...' : '连接设备' }}
        </button>
        <button class="btn" @click="testLock" :disabled="!isConnected || isTesting">
          {{ isTesting ? '测试中...' : '测试锁具' }}
        </button>
        <button class="btn" @click="disconnectDevice" :disabled="!isConnected">
          断开连接
        </button>
      </view>
      
      <view class="log-section">
        <text class="log-title">操作日志</text>
        <scroll-view class="log-content" scroll-y>
          <text v-for="(log, index) in logs" :key="index" class="log-item">{{ log }}</text>
        </scroll-view>
      </view>
    </view>
  </view>
</template>

<script>
import blueApi from '../../utils/blueApi.js';

export default {
  data() {
    return {
      bluetoothStatus: '未初始化',
      connectionStatus: '未连接',
      deviceMac: '',
      deviceSn: '',
      firmwareVersion: '',
      hardwareVersion: '',
      batteryLevel: 0,
      isScanning: false,
      isConnecting: false,
      isConnected: false,
      isTesting: false,
      hasDevice: false,
      logs: [],
      blueApi: null
    };
  },
  onLoad() {
    this.blueApi = new blueApi();
    this.addLog('应用启动');
  },
  methods: {
    addLog(message) {
      const timestamp = new Date().toLocaleTimeString();
      this.logs.push(`[${timestamp}] ${message}`);
      // 限制日志数量
      if (this.logs.length > 50) {
        this.logs.shift();
      }
    },
    initBluetooth() {
      this.isScanning = true;
      this.bluetoothStatus = '初始化中...';
      this.addLog('开始初始化蓝牙');
      
      this.blueApi.openBluetoothAdapter().then(() => {
        this.bluetoothStatus = '已初始化';
        this.addLog('蓝牙初始化成功');
      }).catch((error) => {
        this.bluetoothStatus = '初始化失败';
        this.addLog(`蓝牙初始化失败: ${error.message}`);
      }).finally(() => {
        this.isScanning = false;
      });
    },
    scanDevices() {
      this.isScanning = true;
      this.addLog('开始搜索设备');
      
      this.blueApi.startBluetoothDevicesDiscovery().then((device) => {
        this.deviceMac = device.mac;
        this.deviceSn = device.sn;
        this.firmwareVersion = device.fwVersion;
        this.hardwareVersion = device.hwVersion;
        this.hasDevice = true;
        this.addLog(`发现设备: ${device.mac}`);
      }).catch((error) => {
        this.addLog(`搜索设备失败: ${error.message}`);
      }).finally(() => {
        this.isScanning = false;
      });
    },
    connectDevice() {
      this.isConnecting = true;
      this.connectionStatus = '连接中...';
      this.addLog('开始连接设备');
      
      this.blueApi.createBLEConnection().then(() => {
        this.isConnected = true;
        this.connectionStatus = '已连接';
        this.addLog('设备连接成功');
      }).catch((error) => {
        this.connectionStatus = '连接失败';
        this.addLog(`设备连接失败: ${error.message}`);
      }).finally(() => {
        this.isConnecting = false;
      });
    },
    testLock() {
      this.isTesting = true;
      this.addLog('开始测试锁具');
      
      this.blueApi.testLock().then((result) => {
        this.batteryLevel = result.battery;
        this.addLog(`测试成功: 电量 ${result.battery}%`);
      }).catch((error) => {
        this.addLog(`测试失败: ${error.message}`);
      }).finally(() => {
        this.isTesting = false;
      });
    },
    disconnectDevice() {
      this.addLog('开始断开连接');
      
      this.blueApi.disconnectDevice().then(() => {
        this.isConnected = false;
        this.connectionStatus = '未连接';
        this.addLog('设备断开连接');
      }).catch((error) => {
        this.addLog(`断开连接失败: ${error.message}`);
      });
    }
  }
};
</script>

<style scoped>
.container {
  padding: 20rpx;
  min-height: 100vh;
  background-color: #f5f5f5;
}

.header {
  background-color: #007aff;
  color: white;
  padding: 30rpx;
  border-radius: 10rpx;
  margin-bottom: 20rpx;
}

.title {
  font-size: 36rpx;
  font-weight: bold;
  text-align: center;
}

.content {
  background-color: white;
  border-radius: 10rpx;
  padding: 20rpx;
}

.status-section {
  margin-bottom: 30rpx;
}

.status-title {
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 20rpx;
  color: #333;
}

.status-item {
  display: flex;
  justify-content: space-between;
  padding: 15rpx 0;
  border-bottom: 1rpx solid #eee;
}

.status-label {
  font-size: 28rpx;
  color: #666;
}

.status-value {
  font-size: 28rpx;
  color: #333;
  font-weight: 500;
}

.button-section {
  display: flex;
  flex-direction: column;
  gap: 15rpx;
  margin-bottom: 30rpx;
}

.btn {
  padding: 20rpx;
  font-size: 30rpx;
  border-radius: 8rpx;
}

.log-section {
  margin-top: 20rpx;
}

.log-title {
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 15rpx;
  color: #333;
}

.log-content {
  height: 300rpx;
  background-color: #f9f9f9;
  padding: 15rpx;
  border-radius: 8rpx;
  font-size: 24rpx;
  line-height: 1.5;
}

.log-item {
  display: block;
  margin-bottom: 10rpx;
  color: #666;
}
</style>