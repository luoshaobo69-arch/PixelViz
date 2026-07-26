<p align="center">
  <img src="https://img.shields.io/badge/Three.js-0.170-black?logo=threedotjs" alt="Three.js">
  <img src="https://img.shields.io/badge/OpenCV-4.9-green?logo=opencv" alt="OpenCV">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/license-Commercial-blue" alt="License">
</p>

<h1 align="center">🎛 PixelViz</h1>
<p align="center"><strong>3D 像素可视化 — 本地 Python → 浏览器实时渲染</strong></p>

<p align="center">
  <em>在 VSCode / PyCharm 中写 Python 处理图像 → 浏览器 3D 可视化自动更新</em>
</p>

<p align="center">
  <img src="picture/PixelViz.png" alt="PixelViz Banner" width="800">
</p>

---

## 🚀 快速开始

### 方式一：纯前端（最快）

```bash
npx serve . -p 3000
# 打开 http://localhost:3000
# 上传图片 / 摄像头 / 视频 → 直接可视化
```

### 方式二：Python API 模式（pip 安装，推荐）

```bash
# 1. 进入项目目录，一次性安装（之后可在任意目录使用）
cd PixelViz
pip install -e .

# 2. 启动服务器
pixelviz serve
# → 浏览器打开 http://localhost:8765

# 3. 在任意目录的 VSCode / PyCharm 中写代码
# import pixelviz as pv  ← 全局可用！
```

> 安装后 `pixelviz` 命令和 `import pixelviz` 在任何目录都可用，不需要复制文件。

<p align="center">
  <img src="picture/界面展示.png" alt="PixelViz 界面展示" width="800">
</p>

---

## 🐍 Python API

### 安装

```bash
pip install aiohttp numpy opencv-python requests
```

### 启动服务器

```bash
python server.py
```

```
╔══════════════════════════════════════╗
║        🎛  PixelViz Server          ║
╠══════════════════════════════════════╣
║  浏览器 → http://localhost:8765     ║
║  API    → POST /api/update          ║
║  WS     → ws://localhost:8765/ws    ║
╚══════════════════════════════════════╝
```

### 基础用法

```python
import cv2
import pixelviz as pv

# 读取图像
img = cv2.imread('photo.jpg')
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# 处理图像
img = cv2.GaussianBlur(img, (7, 7), 2)

# 发送到浏览器 3D 可视化
pv.show(img)
```

### API 参考

#### `pixelviz.show(image, resolution=64, channel='luminance', height_scale=1.5, *, server='http://localhost:8765')`

将 numpy 数组发送到 PixelViz 进行 3D 可视化。

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `image` | `np.ndarray` | *必填* | 图像数组 — 支持灰度 (H×W)、RGB (H×W×3)、RGBA (H×W×4) |
| `resolution` | `int` | `64` | 网格精度，范围 24–120，值越大柱体越密 |
| `channel` | `str` | `'luminance'` | 可视化通道：`'red'` / `'green'` / `'blue'` / `'luminance'` |
| `height_scale` | `float` | `1.5` | 柱体高度缩放，范围 0.3–4.0 |
| `server` | `str` | `'http://localhost:8765'` | PixelViz 服务器地址 |

**返回值**: `{'status': 'ok', 'viewers': 1}` 或 `{'error': '...'}`

#### `pixelviz.show_file(path, resolution=64, channel='luminance', height_scale=1.5, *, server='http://localhost:8765')`

读取图像文件并发送到 PixelViz。参数同 `show()`，`path` 为文件路径字符串。

#### `pixelviz.status(server='http://localhost:8765')`

检查 PixelViz 服务器状态。返回连接信息和当前浏览器查看者数量。

### 使用示例

```python
import cv2
import numpy as np
import pixelviz as pv

# ── 基础操作 ──────────────────────────

# 从文件
pv.show_file('photo.jpg', resolution=80)

# 红通道可视化
img = cv2.imread('photo.jpg')
pv.show(img, channel='red', height_scale=2.0)

# ── 滤波处理 ──────────────────────────

img = cv2.imread('photo.jpg')
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# 高斯模糊
img = cv2.GaussianBlur(img, (7, 7), 2)
pv.show(img)
```

<p align="center">
  <img src="picture/高斯滤波可视化.png" alt="高斯滤波 3D 可视化效果" width="700">
</p>

```python
# 中值滤波
img = cv2.medianBlur(img, 5)
pv.show(img, channel='blue')

# Canny 边缘检测
gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
edges = cv2.Canny(gray, 80, 200)
pv.show(edges, channel='red')

# ── 形态学操作 ────────────────────────

kernel = np.ones((5, 5), np.uint8)
img = cv2.imread('photo.jpg')

# 腐蚀 / 膨胀 / 开运算 / 闭运算
eroded = cv2.erode(img, kernel)
pv.show(eroded, resolution=80)

dilated = cv2.dilate(img, kernel)
pv.show(dilated, resolution=80)

# ── 数据增强 ──────────────────────────

img = cv2.imread('photo.jpg')

# 翻转
flipped = cv2.flip(img, 1)
pv.show(flipped)

# 旋转
rotated = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
pv.show(rotated)

# 亮度对比度调整
alpha, beta = 1.5, 30
adjusted = np.clip(alpha * img.astype(np.int32) + beta, 0, 255).astype(np.uint8)
pv.show(adjusted, channel='luminance')

# ── 批量处理 ──────────────────────────

import glob

for path in sorted(glob.glob('frames/*.jpg')):
    img = cv2.imread(path)
    processed = cv2.Canny(img, 80, 200)
    pv.show(processed, channel='red')
    # 浏览器自动更新为最新帧

# ── 检查状态 ──────────────────────────

print(pv.status())
# {'server': 'running', 'viewers': 1, 'endpoints': {...}}
```

---

## 🔌 HTTP API（直接调用）

如果不想用 `pixelviz.py`，可以直接 POST JSON：

```bash
curl -X POST http://localhost:8765/api/update \
  -H "Content-Type: application/json" \
  -d '{"image":"<base64-png>","resolution":64,"channel":"luminance","height_scale":1.5}'
```

**端点**：

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/` | 可视化界面 |
| `GET` | `/api/status` | 服务器状态 |
| `POST` | `/api/update` | 发送图像数据 |
| `WS` | `/ws` | 浏览器 WebSocket |

---

## 📂 项目结构

```
PixelViz/
├── index.html              # 3D 可视化前端
├── pyproject.toml          # Python 包配置 (pip install -e .)
├── server.py               # 快捷启动入口
├── pixelviz/               # Python 包
│   ├── __init__.py          #   API: show() / show_file() / status()
│   ├── server.py            #   aiohttp 服务器
│   └── cli.py               #   CLI: pixelviz serve
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🛠 工作原理

```
VSCode / PyCharm (任意目录)
        │
        │  import pixelviz as pv
        │  pv.show(img)
        ▼
┌──────────────────┐
│  pixelviz serve  │  Python (aiohttp)
│  :8765           │
├──────────────────┤
│ POST /api/update │← 接收图像数据 (base64 PNG)
│ WebSocket /ws    │→ 推送到浏览器
└──────┬───────────┘
       │  real-time
       ▼
┌──────────────────┐
│   index.html     │  浏览器
│   Three.js       │
├──────────────────┤
│ 接收 → 解码     │
│ → Canvas → 3D   │
│ 柱体自动更新    │
└──────────────────┘
```

---

## 📄 License

**个人/自部署免费** — 你可以自由使用、修改和部署本项目用于个人或非商业目的。

**商业使用需授权** — 如需将 PixelViz 用于商业产品或服务，请联系作者获取商业许可。

📧 联系方式：luoshaobo69@gmail.com / 2796201723@qq.com

© 2025 PixelViz
