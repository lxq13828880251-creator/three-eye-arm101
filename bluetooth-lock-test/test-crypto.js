// 测试 crypto 模块
console.log('Testing crypto module...');
console.log('typeof crypto:', typeof crypto);
if (crypto) {
  console.log('crypto methods:', Object.keys(crypto));
  console.log('crypto.hash:', crypto.hash);
}
