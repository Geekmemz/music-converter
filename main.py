#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
音乐格式转换器 - 主程序入口
支持 QQ音乐 / 网易云音乐 加密格式转换为通用音频格式

用法:
    python main.py              # 启动 GUI 界面
    python main.py --help       # 显示帮助
    python main.py <文件>       # 命令行转换
"""

import sys
import os
from pathlib import Path

# 确保可以导入本地模块
sys.path.insert(0, str(Path(__file__).parent))


def main():
    """主入口函数"""
    
    # 命令行模式
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        if arg in ('-h', '--help'):
            print(__doc__)
            print("支持的格式:")
            print("  QQ音乐: .qmc0, .qmc3, .qmcflac, .mflac, .mgg")
            print("  网易云: .ncm")
            return
        
        if arg in ('-v', '--version'):
            print("音乐格式转换器 v1.0.0")
            return
        
        # 转换文件
        from core.converter import MusicConverter
        
        converter = MusicConverter()
        
        if os.path.isfile(arg):
            print(f"正在转换: {arg}")
            success, output, error = converter.convert_file(arg)
            if success:
                print(f"✓ 转换成功: {output}")
            else:
                print(f"✗ 转换失败: {error}")
        
        elif os.path.isdir(arg):
            files = converter.scan_directory(arg)
            print(f"找到 {len(files)} 个文件")
            
            def on_progress(completed, total, current, success):
                status = "✓" if success else "✗"
                print(f"[{completed}/{total}] {status} {Path(current).name}")
            
            results = converter.convert_batch(files, progress_callback=on_progress)
            
            success_count = sum(1 for r in results if r[1])
            print(f"\n完成: {success_count}/{len(results)} 成功")
        
        else:
            print(f"错误: 文件不存在 - {arg}")
        
        return
    
    # GUI 模式
    try:
        from gui.app import run_app
        run_app()
    except ImportError as e:
        print(f"启动 GUI 失败: {e}")
        print("请确保已安装所需依赖: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == '__main__':
    main()
