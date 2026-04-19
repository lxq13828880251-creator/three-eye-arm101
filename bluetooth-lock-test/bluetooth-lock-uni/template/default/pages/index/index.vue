<template>
	<view class="content">
		<text class="title">蓝牙锁测试工具</text>
		
		<view class="btn-container">
			<button type="primary" @click="initBluetooth" :disabled="isInitializing">{{isInitializing ? '初始化中...' : '初始化蓝牙'}}</button>
			<button type="primary" @click="searchDevice" :disabled="isSearching || !isBluetoothReady">{{isSearching ? '搜索中...' : '搜索设备'}}</button>
			<button type="primary" @click="connectDevice" :disabled="isConnecting || !discoveredDevice">{{isConnecting ? '连接中...' : '连接设备'}}</button>
			<button type="primary" @click="testLock" :disabled="isTesting || !isConnected">{{isTesting ? '测试中...' : '测试锁具'}}</button>
			<button type="warn" @click="disconnectDevice" :disabled="!isConnected">断开连接</button>
		</view>
		
		<view class="info-container">
			<text class="info-title">设备信息</text>
			<view class="info-item">
				<text class="info-label">MAC地址：</text>
				<text class="info-value">{{deviceInfo.mac || '未连接'}}</text>
			</view>
			<view class="info-item">
				<text class="info-label">设备ID：</text>
				<text class="info-value">{{deviceInfo.deviceId || '未连接'}}</text>
			</view>
			<view class="info-item">
				<text class="info-label">SN号：</text>
				<text class="info-value">{{deviceInfo.sn || '未连接'}}</text>
			</view>
			<view class="info-item">
				<text class="info-label">硬件版本：</text>
				<text class="info-value">{{deviceInfo.hwVersion || '未连接'}}</text>
			</view>
			<view class="info-item">
				<text class="info-label">固件版本：</text>
				<text class="info-value">{{deviceInfo.fwVersion || '未连接'}}</text>
			</view>
			<view class="info-item">
				<text class="info-label">电量：</text>
				<text class="info-value">{{deviceInfo.battery || '未连接'}}%</text>
			</view>
		</view>
		
		<view class="log-container">
			<text class="info-title">操作日志</text>
			<scroll-view class="log-content" scroll-y="true">
				<text v-for="(log, index) in logs" :key="index" class="log-item">{{log}}</text>
			</scroll-view>
		</view>
	</view>
</template>

<script>
	import blueApi from '../../../../blueApi.js';
		export default {
			data() {
				return {
					title: '蓝牙锁测试',
					blueApi: null,
					isBluetoothReady: false,
					isInitializing: false,
					isSearching: false,
					isConnecting: false,
					isTesting: false,
					isConnected: false,
					discoveredDevice: null,
					deviceInfo: {
						mac: '',
						deviceId: '',
						sn: '',
						hwVersion: '',
						fwVersion: '',
						battery: ''
					},
					logs: []
				}
			},
			onLoad() {
				this.blueApi = new blueApi();
				this.addLog('应用已启动');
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
				
				async initBluetooth() {
					try {
						this.isInitializing = true;
						this.addLog('开始初始化蓝牙...');
						await this.blueApi.openBluetoothAdapter();
						this.isBluetoothReady = true;
						this.addLog('蓝牙初始化成功');
					} catch (error) {
						this.addLog('蓝牙初始化失败: ' + error.message);
					} finally {
						this.isInitializing = false;
					}
				},
				
				async searchDevice() {
					try {
						this.isSearching = true;
						this.addLog('开始搜索设备...');
						const device = await this.blueApi.startBluetoothDevicesDiscovery();
						this.discoveredDevice = device;
						this.deviceInfo = {
							mac: device.mac,
							deviceId: device.deviceId,
							sn: device.sn,
							hwVersion: device.hwVersion,
							fwVersion: device.fwVersion,
							battery: ''
						};
						this.addLog('发现设备: ' + device.mac);
					} catch (error) {
						this.addLog('搜索设备失败: ' + error.message);
					} finally {
						this.isSearching = false;
					}
				},
				
				async connectDevice() {
					try {
						this.isConnecting = true;
						this.addLog('开始连接设备...');
						await this.blueApi.createBLEConnection();
						this.isConnected = true;
						this.addLog('设备连接成功');
					} catch (error) {
						this.addLog('连接设备失败: ' + error.message);
					} finally {
						this.isConnecting = false;
					}
				},
				
				async testLock() {
					try {
						this.isTesting = true;
						this.addLog('开始测试锁具...');
						const result = await this.blueApi.testLock();
						this.deviceInfo.battery = result.battery;
						this.addLog('测试成功！电量: ' + result.battery + '%');
					} catch (error) {
						this.addLog('测试失败: ' + error.message);
					} finally {
						this.isTesting = false;
					}
				},
				
				async disconnectDevice() {
					try {
						this.addLog('开始断开连接...');
						await this.blueApi.disconnectDevice();
						this.isConnected = false;
						this.discoveredDevice = null;
						this.deviceInfo = {
							mac: '',
							deviceId: '',
							sn: '',
							hwVersion: '',
							fwVersion: '',
							battery: ''
						};
						this.addLog('连接已断开');
					} catch (error) {
						this.addLog('断开连接失败: ' + error.message);
					}
				}
			}
		}
</script>

<style>
	.content {
		display: flex;
		flex-direction: column;
		padding: 20rpx;
		min-height: 100vh;
	}

	.title {
		font-size: 36rpx;
		font-weight: bold;
		text-align: center;
		margin: 30rpx 0;
		color: #333;
	}

	.btn-container {
		display: flex;
		flex-direction: column;
		gap: 15rpx;
		margin: 20rpx 0;
	}

	button {
		height: 80rpx;
		font-size: 32rpx;
	}

	.info-container {
		background-color: #f5f5f5;
		border-radius: 10rpx;
		padding: 20rpx;
		margin: 20rpx 0;
	}

	.info-title {
		font-size: 30rpx;
		font-weight: bold;
		margin-bottom: 15rpx;
		color: #333;
	}

	.info-item {
		display: flex;
		margin: 10rpx 0;
	}

	.info-label {
		width: 150rpx;
		font-size: 28rpx;
		color: #666;
	}

	.info-value {
		flex: 1;
		font-size: 28rpx;
		color: #333;
		word-break: break-all;
	}

	.log-container {
		flex: 1;
		background-color: #f5f5f5;
		border-radius: 10rpx;
		padding: 20rpx;
		margin: 20rpx 0;
	}

	.log-content {
		height: 300rpx;
		background-color: #fff;
		border-radius: 5rpx;
		padding: 10rpx;
	}

	.log-item {
		display: block;
		font-size: 24rpx;
		line-height: 40rpx;
		color: #666;
	}
</style>
