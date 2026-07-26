"""
PixelViz CLI — 命令行入口

用法:
    pixelviz serve          # 启动服务器 (默认 :8765)
    pixelviz serve -p 9000  # 指定端口
    pixelviz status         # 检查服务器状态
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(
        prog='pixelviz',
        description='PixelViz — 3D 像素可视化服务器'
    )
    sub = parser.add_subparsers(dest='command')

    # pixelviz serve
    p_serve = sub.add_parser('serve', help='启动 PixelViz 服务器')
    p_serve.add_argument('-p', '--port', type=int, default=8765, help='监听端口 (默认 8765)')
    p_serve.add_argument('--host', default='0.0.0.0', help='绑定地址 (默认 0.0.0.0)')

    # pixelviz status
    sub.add_parser('status', help='检查服务器状态')

    args = parser.parse_args()

    if args.command == 'serve':
        from pixelviz.server import start
        start(host=args.host, port=args.port)
    elif args.command == 'status':
        from pixelviz import status
        result = status()
        if 'error' in result:
            print(f'服务器未运行: {result["error"]}')
            sys.exit(1)
        print(f'服务器: {result.get("server", "?")}')
        print(f'浏览器连接数: {result.get("viewers", 0)}')
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
