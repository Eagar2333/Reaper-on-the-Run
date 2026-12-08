// 使用 import 语法引入模块
import express from 'express';
import { createProxyMiddleware } from 'http-proxy-middleware';
import path from 'path';
import { fileURLToPath } from 'url';
import { dirname } from 'path';

// ES Module 中获取 __dirname 的标准方法
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const app = express();
const port = 3000;

// 1. API 代理: 处理所有以 /api 开头的请求
app.use('/api', createProxyMiddleware({
  target: 'http://localhost:8000', // 你的后端API服务器地址
  changeOrigin: true,
}));

// 2. 静态资源服务: 托管 dist 文件夹中的文件
app.use(express.static(path.join(__dirname, 'dist')));

// 3. SPA 回退机制: 捕获所有其他请求并返回 index.html
app.use((req, res, next) => {
  res.sendFile(path.join(__dirname, 'dist', 'index.html'));
});

// 启动服务器
app.listen(port, () => {
  console.log(`✅ 生产环境服务器已启动，正在监听 http://localhost:${port}`);
  console.log('   静态文件目录: ./dist');
  console.log('   API 代理: /api -> http://localhost:8000');
});