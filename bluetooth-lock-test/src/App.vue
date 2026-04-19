<script>
export default {
  onLaunch() {
    console.log('App launched');
  },
  onShow() {
    console.log('App shown');
  },
  onHide() {
    console.log('App hidden');
  }
};
</script>

<template>
  <view class="app-container">
    <pages></pages>
  </view>
</template>

<style>
/* 全局样式 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.app-container {
  min-height: 100vh;
  background-color: #f5f5f5;
}

/* 按钮样式 */
button {
  padding: 15rpx;
  border: none;
  border-radius: 8rpx;
  font-size: 30rpx;
  color: white;
  background-color: #007aff;
  cursor: pointer;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

/* 输入框样式 */
input {
  padding: 15rpx;
  border: 1rpx solid #ddd;
  border-radius: 8rpx;
  font-size: 28rpx;
}

/* 文本样式 */
text {
  font-size: 28rpx;
  color: #333;
}

/* 加载样式 */
.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20rpx;
}
</style>
