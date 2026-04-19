// Crypto polyfill for HBuilderX build
globalThis.crypto = globalThis.crypto || {
  hash: function() {
    console.warn('crypto.hash is not implemented, using polyfill');
    return '';
  },
  // 添加其他可能需要的 crypto 方法
  subtle: {
    digest: async function() {
      console.warn('crypto.subtle.digest is not implemented, using polyfill');
      return new ArrayBuffer(0);
    }
  }
};
