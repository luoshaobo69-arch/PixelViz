"""
PixelViz Python Client — 从本地 Python 代码发送图像到 3D 可视化

安装:
    pip install -e .    # 在 PixelViz 项目根目录执行一次

用法:
    import cv2
    import pixelviz as pv

    img = cv2.imread('photo.jpg')
    img = cv2.GaussianBlur(img, (7,7), 2)
    pv.show(img)                        # 发送到浏览器 3D 可视化

    # 或者直接从文件
    pv.show_file('photo.jpg')

    # 参数控制
    pv.show(img, resolution=80, channel='red', height_scale=2.0)
"""

import base64
from typing import Optional
import numpy as np

try:
    import cv2
    _HAS_CV2 = True
except ImportError:
    _HAS_CV2 = False

try:
    import requests
    _HAS_REQUESTS = True
except ImportError:
    _HAS_REQUESTS = False

# 默认服务器地址
SERVER = 'http://localhost:8765'


# ── Public API ────────────────────────────────────────────

def show(
    image: np.ndarray,
    resolution: int = 64,
    channel: str = 'luminance',
    height_scale: float = 1.5,
    *,
    server: str = SERVER,
) -> dict:
    """
    将 numpy 图像数组发送到 PixelViz 进行 3D 可视化。

    参数:
        image:       numpy 数组 — 灰度 (H×W) / RGB (H×W×3) / RGBA (H×W×4)
        resolution:  网格精度 24~120，默认 64
        channel:     'red' | 'green' | 'blue' | 'luminance'
        height_scale: 柱体高度缩放 0.3~4.0
        server:      PixelViz 服务器地址

    返回:
        {'status': 'ok', 'viewers': 1} 或 {'error': '...'}

    示例:
        >>> img = cv2.imread('photo.jpg')
        >>> img = cv2.GaussianBlur(img, (7,7), 2)
        >>> pv.show(img, channel='red')
    """
    _check_deps()

    rgba = _to_rgba(image)
    if rgba is None:
        return {'error': '无法转换图像格式，请传入 numpy 数组 (H×W, H×W×3, H×W×4)'}

    if _HAS_CV2:
        rgba = cv2.resize(rgba, (resolution, resolution), interpolation=cv2.INTER_NEAREST)
    else:
        h, w = rgba.shape[:2]
        rx = np.linspace(0, w - 1, resolution, dtype=np.int32)
        ry = np.linspace(0, h - 1, resolution, dtype=np.int32)
        rgba = rgba[ry[:, None], rx]

    if _HAS_CV2:
        bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
        _, buf = cv2.imencode('.png', bgra)
        b64 = base64.b64encode(buf).decode()
    else:
        import io
        from PIL import Image
        buf = io.BytesIO()
        Image.fromarray(rgba).save(buf, format='PNG')
        b64 = base64.b64encode(buf.getvalue()).decode()

    payload = {
        'image': b64,
        'resolution': resolution,
        'channel': channel,
        'height_scale': height_scale,
    }

    try:
        resp = requests.post(f'{server}/api/update', json=payload, timeout=5)
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {'error': f'无法连接到 {server}，请先启动服务器: pixelviz serve'}
    except Exception as e:
        return {'error': str(e)}


def show_file(
    path: str,
    resolution: int = 64,
    channel: str = 'luminance',
    height_scale: float = 1.5,
    *,
    server: str = SERVER,
) -> dict:
    """
    读取图像文件并发送到 PixelViz。

    示例:
        >>> pv.show_file('photo.jpg', resolution=80)
    """
    _check_deps()
    if not _HAS_CV2:
        return {'error': 'show_file() 需要 opencv-python: pip install opencv-python'}

    img = cv2.imread(path)
    if img is None:
        return {'error': f'无法读取文件: {path}'}
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return show(img, resolution=resolution, channel=channel, height_scale=height_scale, server=server)


def status(server: str = SERVER) -> dict:
    """检查 PixelViz 服务器状态"""
    _check_deps()
    try:
        resp = requests.get(f'{server}/api/status', timeout=3)
        return resp.json()
    except Exception as e:
        return {'error': str(e)}


# ── Internal ──────────────────────────────────────────────

def _check_deps():
    if not _HAS_REQUESTS:
        raise ImportError('需要 requests: pip install requests')


def _to_rgba(img: np.ndarray) -> Optional[np.ndarray]:
    if img.dtype != np.uint8:
        img = (img * 255).astype(np.uint8) if img.max() <= 1.0 else img.astype(np.uint8)

    if img.ndim == 2:
        return np.dstack([img, img, img, np.full_like(img, 255)])
    elif img.ndim == 3 and img.shape[2] == 3:
        return np.dstack([img, np.full(img.shape[:2], 255, dtype=np.uint8)])
    elif img.ndim == 3 and img.shape[2] == 4:
        return img
    return None
