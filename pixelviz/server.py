"""
PixelViz WebSocket 服务器 — 桥接 Python 客户端与浏览器

由 CLI 或直接调用启动。
"""

import asyncio
from aiohttp import web

BROWSERS: set[web.WebSocketResponse] = set()


async def _index(request: web.Request) -> web.FileResponse:
    """托管 index.html"""
    from pathlib import Path
    html_path = Path(__file__).parent.parent / 'index.html'
    return web.FileResponse(html_path)


async def _ws(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    BROWSERS.add(ws)
    try:
        async for _ in ws:
            pass
    finally:
        BROWSERS.discard(ws)
    return ws


async def _update(request: web.Request) -> web.Response:
    """POST /api/update — 接收图像，广播到浏览器"""
    try:
        data = await request.json()
    except Exception:
        return web.json_response({'error': '请求体需为 JSON'}, status=400)

    disconnected = set()
    for ws in list(BROWSERS):
        try:
            await ws.send_json(data)
        except Exception:
            disconnected.add(ws)
    BROWSERS.difference_update(disconnected)
    return web.json_response({'status': 'ok', 'viewers': len(BROWSERS)})


async def _status(request: web.Request) -> web.Response:
    return web.json_response({
        'server': 'running',
        'viewers': len(BROWSERS),
        'endpoints': {
            'update': 'POST /api/update',
            'status': 'GET /api/status',
            'ws': 'ws://localhost:8765/ws',
        }
    })


def create_app() -> web.Application:
    app = web.Application()
    app.router.add_get('/', _index)
    app.router.add_get('/ws', _ws)
    app.router.add_post('/api/update', _update)
    app.router.add_get('/api/status', _status)
    return app


def start(host: str = '0.0.0.0', port: int = 8765):
    """启动服务器（阻塞）"""
    print('╔══════════════════════════════════════╗')
    print('║        🎛  PixelViz Server          ║')
    print('╠══════════════════════════════════════╣')
    print(f'║  浏览器 → http://localhost:{port}     ║')
    print('║  API    → POST /api/update          ║')
    print('║  WS     → ws://localhost:{port}/ws    ║')
    print('╚══════════════════════════════════════╝')
    app = create_app()
    web.run_app(app, host=host, port=port, print=lambda *a: None)
