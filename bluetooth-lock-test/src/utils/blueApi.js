import aes from './aes.js';

class blueApi {
  constructor() {
    this.deviceId = '';
    this.serviceId = '';
    this.characteristicId = '';
    this.servicweId = '0000CCD0-0000-1000-8000-00805F9B34FB'; //同时具有可读、可写、通知三种属性的UUID
    this.notifyCharacteristicsId = ''; //通知特征值UUID
    this.writeCharacteristicsId = ''; //可写特征值uuid
    this.readCharacteristicsId = '';
    this.totalLength = 0;
    this.key = "2B7E1516010101010101010101010101"; //加密key
    this.nonce = "";
    this.hander = "61697061646c6f636b3836323331"; //加密头
    this.ccmEncryptHexStr = ""; //开锁加密后的指令
    this.setEncryptHexStr = ''; //设置开锁密码指令
    this.lockSn = '';
    this.newlockSn = '';
    this.lockFW = '';
    this.lockHW = '';
    this.lockVerion = '';
    this.mac = '';
    this.randomVal = '';
    this.jieshoudao = '';
    this.isFirstReadNum = 0;
    this.hwVersion = '';
    this.fwVersion = '';
    this.count = 0;
    this.counts = 0;
    this.newPsw = '';
    this.electric = '';
    this.discoveredDevice = null;
  }

  //ECB加密
  ecbEncryPt(contentVal, keyVal) {
    const content = aes.hex_to_bytes(contentVal);
    const keys = aes.hex_to_bytes(keyVal);
    return aes.AES_ECB.encrypt(content, keys);
  }

  //CCM加密
  ccmEncryPt(hander, contentVal, keyVal, nonceVal) {
    var handerBytes = aes.hex_to_bytes(hander);
    const content = aes.hex_to_bytes(contentVal);
    const keys = aes.hex_to_bytes(keyVal);
    const nonce = aes.hex_to_bytes(nonceVal);
    return aes.AES_CCM.encrypt(content, keys, nonce, handerBytes, 4);
  }

  //CCM解密
  ccmDectyPt(hander, contentVal, keyVal, nonceVal) {
    var handerBytes = aes.hex_to_bytes(hander);
    const content = aes.hex_to_bytes(contentVal);
    const keys = aes.hex_to_bytes(keyVal);
    const nonce = aes.hex_to_bytes(nonceVal);
    try {
      return aes.AES_CCM.decrypt(content, keys, nonce, handerBytes, 4);
    } catch (err) {
      console.log("解密异常：" + err);
      return null;
    }
  }

  //判断操作系统类型
  getPlatform() {
    const platform = uni.getSystemInfoSync().platform;
    if (platform === 'ios') {
      return 'ios';
    } else if (platform === 'android') {
      return 'android';
    } else {
      return 'pc';
    }
  }

  //蓝牙初始化
  openBluetoothAdapter() {
    return new Promise((resolve, reject) => {
      uni.showLoading({
        title: '初始化中...',
      });
      
      //初始化值
      this.count = 0;
      this.counts = 0;
      this.ccmEncryptHexStr = '';
      this.setEncryptHexStr = '';
      
      uni.closeBluetoothAdapter({
        success: () => {
          uni.openBluetoothAdapter({ // 初始化蓝牙模块
            success: (res) => {
              console.log('初始化蓝牙成功');
              uni.hideLoading();
              resolve();
            },
            fail: (err) => {
              console.log(err);
              uni.hideLoading();
              reject(err);
            }
          });
        },
        fail: (err) => {
          uni.openBluetoothAdapter({
            success: (res) => {
              console.log('初始化蓝牙成功');
              uni.hideLoading();
              resolve();
            },
            fail: (err) => {
              console.log(err);
              uni.hideLoading();
              reject(err);
            }
          });
        }
      });
    });
  }

  //开始搜索设备
  startBluetoothDevicesDiscovery() {
    return new Promise((resolve, reject) => {
      uni.showLoading({
        title: '搜索设备中...',
      });
      
      uni.startBluetoothDevicesDiscovery({
        powerLevel: 'high',
        services: ['CCD0'],
        allowDuplicatesKey: false,
        success: (res) => {
          console.log("开始搜索设备", res);
          
          //监听设备发现
          uni.onBluetoothDeviceFound((res) => {
            console.log("发现设备", res);
            
            for (let i = 0; i < res.devices.length; i++) {
              const device = res.devices[i];
              
              //解析广播数据
              const advertisData = this.ab2hex(device.advertisData);
              console.log("广播数据", advertisData);
              
              if (advertisData && advertisData.length >= 30) {
                this.randomVal = advertisData.substring(0, 8);
                this.lockSn = advertisData.substring(8, 12);
                this.hwVersion = advertisData.substring(12, 14);
                this.fwVersion = advertisData.substring(14, 18);
                this.lockVerion = "Hw：" + this.hwVersion + " Fw:" + this.fwVersion;
                this.mac = advertisData.slice(18, 30);
                this.mac = this.str2mac(this.mac);
                
                console.log("设备信息:", {
                  mac: this.mac,
                  sn: this.lockSn,
                  hwVersion: this.hwVersion,
                  fwVersion: this.fwVersion
                });
                
                //加密开始
                //获取到key信息后  进行nonce获取操作
                var mic = "000000000000000000000000";
                mic = this.randomVal + mic;
                console.log("广播数据截取:" + this.randomVal + "mic:" + mic);
                
                var ecbEncVal = aes.bytes_to_hex(this.ecbEncryPt(mic, this.key));
                console.log("ECB加密结果:", ecbEncVal);
                
                if (ecbEncVal && ecbEncVal.length == 32) {
                  //数据的截取拼接
                  var num1 = ecbEncVal.substring(16, 18);
                  var num2 = ecbEncVal.substring(14, 16);
                  var num3 = ecbEncVal.substring(22, 24);
                  var num4 = ecbEncVal.substring(10, 12);
                  var num5 = ecbEncVal.substring(4, 6);
                  var num6 = ecbEncVal.substring(20, 22);
                  var num7 = ecbEncVal.substring(8, 10);
                  var num8 = ecbEncVal.substring(28, 30);
                  var num9 = ecbEncVal.substring(0, 2);
                  var num10 = ecbEncVal.substring(12, 14);
                  var num11 = ecbEncVal.substring(26, 28);
                  var num12 = ecbEncVal.substring(18, 20);
                  this.nonce = num1 + num2 + num3 + num4 + num5 + num6 + num7 + num8 + num9 + num10 + num11 + num12;
                  
                  console.log("nonce:", this.nonce);
                  
                  this.deviceId = device.deviceId;
                  this.discoveredDevice = {
                    deviceId: device.deviceId,
                    mac: this.mac,
                    sn: this.lockSn,
                    hwVersion: this.hwVersion,
                    fwVersion: this.fwVersion
                  };
                  
                  //停止搜索
                  uni.stopBluetoothDevicesDiscovery();
                  uni.hideLoading();
                  resolve(this.discoveredDevice);
                  return;
                }
              }
            }
          });
          
          //设置搜索超时
          setTimeout(() => {
            uni.stopBluetoothDevicesDiscovery();
            uni.hideLoading();
            reject(new Error('搜索设备超时'));
          }, 10000);
        },
        fail: (err) => {
          console.log("蓝牙搜寻失败", err);
          uni.stopBluetoothDevicesDiscovery();
          uni.hideLoading();
          reject(err);
        }
      });
    });
  }

  //字符串转mac格式
  str2mac(str) {
    return str.replace(/\w(?=(\w{2})+$)/g, "$&");
  }

  //连接设备
  createBLEConnection() {
    return new Promise((resolve, reject) => {
      if (!this.deviceId) {
        reject(new Error('未发现设备'));
        return;
      }
      
      uni.showLoading({
        title: '连接中...',
      });
      
      uni.createBLEConnection({
        deviceId: this.deviceId,
        success: (res) => {
          console.log("蓝牙设备已连接");
          uni.hideLoading();
          
          //获取服务
          this.getBLEDeviceServices().then(() => {
            resolve();
          }).catch((error) => {
            reject(error);
          });
        },
        fail: (err) => {
          console.log("连接失败", err);
          uni.hideLoading();
          reject(err);
        }
      });
    });
  }

  //获取设备服务
  getBLEDeviceServices() {
    return new Promise((resolve, reject) => {
      uni.getBLEDeviceServices({
        deviceId: this.deviceId,
        success: (res) => {
          console.log("蓝牙服务数据", res);
          
          for (let i = 0; i < res.services.length; i++) {
            if (res.services[i].uuid == this.servicweId) {
              this.serviceId = res.services[i].uuid;
              console.log("蓝牙服务id", res.services[i].uuid);
              
              //获取特征值
              this.getBLEDeviceCharacteristics().then(() => {
                resolve();
              }).catch((error) => {
                reject(error);
              });
              return;
            }
          }
          
          reject(new Error('未找到指定服务'));
        },
        fail: (err) => {
          console.log("获取服务失败", err);
          reject(err);
        }
      });
    });
  }

  //获取特征值
  getBLEDeviceCharacteristics() {
    return new Promise((resolve, reject) => {
      uni.getBLEDeviceCharacteristics({
        deviceId: this.deviceId,
        serviceId: this.serviceId,
        success: (res) => {
          console.log("蓝牙服务特征值", res);
          
          this.readCharacteristicsId = "0000CCD1-0000-1000-8000-00805F9B34FB";
          this.writeCharacteristicsId = "0000CCD2-0000-1000-8000-00805F9B34FB";
          
          resolve();
        },
        fail: (err) => {
          console.log("获取服务中的特征值失败", err);
          reject(err);
        }
      });
    });
  }

  //测试锁具
  testLock() {
    return new Promise((resolve, reject) => {
      this.count = 1;
      
      //开锁
      const openlockkey = '08080606';
      var openlockContent = "016E04" + openlockkey + "000000000000000000";
      
      var ccmEncryptVal = this.ccmEncryPt(this.hander, openlockContent, this.key, this.nonce);
      console.log("开锁密钥加密后的结果：" + aes.bytes_to_hex(ccmEncryptVal));
      this.ccmEncryptHexStr = aes.bytes_to_hex(ccmEncryptVal);
      
      this.writeBLECharacteristicValue(this.ccmEncryptHexStr, 0).then((result) => {
        resolve(result);
      }).catch((error) => {
        reject(error);
      });
    });
  }

  //写入数据
  writeBLECharacteristicValue(value, index1) {
    return new Promise((resolve, reject) => {
      //开始分包
      let dataArray = this.datasubpck(value);
      console.log("分包数据:", dataArray);
      this.totalLength = dataArray.length;
      let subhex = dataArray[index1];
      console.log("当前包索引:", index1);
      
      var typedArray = new Uint8Array(subhex.match(/[\da-f]{2}/gi).map(function (h) {
        return parseInt(h, 16);
      }));
      
      var buffer1 = typedArray.buffer;
      console.log("发送的指令===" + this.ab2hex(buffer1));
      
      uni.writeBLECharacteristicValue({
        deviceId: this.deviceId,
        serviceId: this.serviceId,
        characteristicId: this.writeCharacteristicsId,
        value: buffer1, // 这个输入的指令，需要转换成ArrayBuffer
        success: (res) => {
          console.log("写入成功", res);
          
          //读取返回数据
          setTimeout(() => {
            this.readBLECharacteristicValue().then((result) => {
              resolve(result);
            }).catch((error) => {
              reject(error);
            });
          }, 500);
        },
        fail: (err) => {
          console.log("输入指令失败", err);
          reject(err);
        }
      });
    });
  }

  //读数据
  readBLECharacteristicValue() {
    return new Promise((resolve, reject) => {
      uni.readBLECharacteristicValue({
        deviceId: this.deviceId,
        serviceId: this.serviceId,
        characteristicId: this.readCharacteristicsId,
        success: (res) => {
          console.log("蓝牙返回数据readBLECharacteristicValue", res);
          
          //监听特征值变化
          uni.onBLECharacteristicValueChange((res) => {
            console.log("蓝牙返回数据onBLECharacteristicValueChange", res);
            let receData = this.ab2hex(res.value);
            var decryptVal = this.ccmDectyPt(this.hander, receData, this.key, this.nonce);
            var decryptHexVal = aes.bytes_to_hex(decryptVal);
            console.log("解密后数据:", decryptHexVal);
            
            //电量
            this.electric = decryptHexVal.slice(8, 10);
            this.electric = this.hex2int(this.electric);
            console.log("电量", this.electric);
            
            if (this.count == 1) {
              //锁状态
              let lockState = decryptHexVal.slice(6, 8);
              console.log("lockState:", lockState);
              lockState = this.hex2int(lockState);
              console.log("lockState:", lockState);
              
              if (parseInt(lockState) == 111) { //开锁
                console.log("开锁成功");
                
                //随机八位数新密码
                this.newPsw = parseInt(Math.random() * 100000000) + '';
                this.newPsw = this.newPsw.padStart(8, "0");
                console.log("新密码", this.newPsw);
                
                //随机四位数sn
                this.newlockSn = parseInt(Math.random() * 10000) + '';
                this.newlockSn = this.newlockSn.padStart(4, "0");
                
                //设置新密码
                this.setPassword(this.newPsw, this.newlockSn).then(() => {
                  resolve({ battery: this.electric });
                }).catch((error) => {
                  reject(error);
                });
              } else if (parseInt(lockState) == 100) { //关闭
                console.log("开锁失败");
                reject(new Error('开锁失败'));
              }
            } else if (this.count == 2) {
              //sn
              let snState = decryptHexVal.slice(16, 20);
              console.log("snState:", snState, "newlockSn:", this.newlockSn);
              if (parseInt(snState) == parseInt(this.newlockSn)) { //密码修改成功
                console.log("修改密码成功");
                resolve({ battery: this.electric });
              } else { //密码修改失败
                console.log("修改密码失败");
                reject(new Error('修改密码失败'));
              }
            }
          });
        },
        fail: (res) => {
          console.log("读取失败", res);
          reject(res);
        }
      });
    });
  }

  //设置密码
  setPassword(newPsw, newlockSn) {
    return new Promise((resolve, reject) => {
      this.count = 2;
      console.log("设置密码:", newPsw, newlockSn);
      
      var setlockkey = newPsw + newlockSn + '08080606';
      console.log("setlockkey:", setlockkey);
      var openlockContent = "016F0A" + setlockkey + "000000";
      
      var ccmEncryptVal = this.ccmEncryPt(this.hander, openlockContent, this.key, this.nonce);
      console.log("设置密码加密后的结果：" + aes.bytes_to_hex(ccmEncryptVal));
      this.setEncryptHexStr = aes.bytes_to_hex(ccmEncryptVal);
      
      this.writeBLECharacteristicValue(this.setEncryptHexStr, 0).then(() => {
        resolve();
      }).catch((error) => {
        reject(error);
      });
    });
  }

  //断开连接
  disconnectDevice() {
    return new Promise((resolve, reject) => {
      if (!this.deviceId) {
        resolve();
        return;
      }
      
      uni.closeBLEConnection({
        deviceId: this.deviceId,
        success: (res) => {
          console.log("断开连接成功");
          this.deviceId = '';
          resolve();
        },
        fail: (err) => {
          console.log("断开连接失败", err);
          reject(err);
        }
      });
    });
  }

  // ArrayBuffer转16进度字符串示例
  ab2hex(buffer) {
    var hexArr = Array.prototype.map.call(
      new Uint8Array(buffer),
      function (bit) {
        return ('00' + bit.toString(16)).slice(-2);
      }
    );
    return hexArr.join('');
  }

  //16进制转10进制
  hex2int(hex) {
    var len = hex.length,
      a = new Array(len),
      code;
    for (var i = 0; i < len; i++) {
      code = hex.charCodeAt(i);
      if (48 <= code && code < 58) {
        code -= 48;
      } else {
        code = (code & 0xdf) - 65 + 10;
      }
      a[i] = code;
    }

    return a.reduce(function (acc, c) {
      acc = 16 * acc + c;
      return acc;
    }, 0);
  }

  //分包方法
  datasubpck(datahex) {
    var arrayObj = new Array();
    for (var i = 0; i < datahex.length; i += 40) {
      // 预加 最大包长度，如果依然小于总数据长度，可以取最大包数据大小
      if ((i + 40) < datahex.length) {
        arrayObj.push(datahex.substring(i, i + 40));
      } else {
        arrayObj.push(datahex.substring(i));
      }
    }
    return arrayObj;
  }

  //模态框
  showModal(content) {
    uni.showModal({
      title: '提示',
      content: content,
      success(res) {
        if (res.confirm) {
          console.log('用户点击确定');
        } else if (res.cancel) {
          console.log('用户点击取消');
        }
      }
    });
  }
}

export default blueApi;