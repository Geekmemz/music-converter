"""
Music Converter - 统一的转换管理器
"""

import os
import threading
from pathlib import Path
from typing import List, Optional, Callable, Tuple, Dict, Any
from dataclasses import dataclass
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, as_completed

from .qmc_decoder import QMCDecoder
from .ncm_decoder import NCMDecoder


class ConvertStatus(Enum):
    """转换状态"""
    PENDING = "pending"
    CONVERTING = "converting"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class ConvertTask:
    """转换任务"""
    input_path: str
    output_path: Optional[str] = None
    status: ConvertStatus = ConvertStatus.PENDING
    error: str = ""
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class MusicConverter:
    """音乐格式转换管理器"""
    
    # 支持的所有扩展名
    SUPPORTED_EXTENSIONS = QMCDecoder.SUPPORTED_EXTENSIONS + NCMDecoder.SUPPORTED_EXTENSIONS
    
    def __init__(self):
        self.qmc_decoder = QMCDecoder()
        self.ncm_decoder = NCMDecoder()
        self._lock = threading.Lock()
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持转换"""
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_EXTENSIONS
    
    def get_decoder(self, file_path: str):
        """根据文件类型获取对应的解密器"""
        if self.qmc_decoder.is_supported(file_path):
            return self.qmc_decoder
        elif self.ncm_decoder.is_supported(file_path):
            return self.ncm_decoder
        return None
    
    def get_output_extension(self, file_path: str) -> str:
        """获取输出文件扩展名"""
        if self.qmc_decoder.is_supported(file_path):
            return self.qmc_decoder.get_output_extension(file_path)
        elif self.ncm_decoder.is_supported(file_path):
            # NCM 需要解析文件获取格式
            metadata = self.ncm_decoder.get_metadata(file_path)
            return f".{metadata.get('format', 'mp3')}"
        return '.mp3'
    
    def get_metadata(self, file_path: str) -> Dict[str, Any]:
        """获取文件元数据"""
        decoder = self.get_decoder(file_path)
        if decoder:
            return decoder.get_metadata(file_path)
        return {}
    
    def convert_file(
        self,
        input_path: str,
        output_dir: Optional[str] = None,
        output_filename: Optional[str] = None,
        progress_callback: Optional[Callable[[str, float], None]] = None
    ) -> Tuple[bool, str, str]:
        """
        转换单个文件
        
        Args:
            input_path: 输入文件路径
            output_dir: 输出目录（可选）
            output_filename: 输出文件名（可选）
            progress_callback: 进度回调 (file_path, progress)
            
        Returns:
            Tuple[bool, str, str]: (成功, 输出路径, 错误信息)
        """
        decoder = self.get_decoder(input_path)
        
        if decoder is None:
            return False, "", f"不支持的文件格式: {Path(input_path).suffix}"
        
        # 确定输出路径
        output_path = None
        if output_dir or output_filename:
            input_p = Path(input_path)
            out_ext = self.get_output_extension(input_path)
            
            if output_filename:
                # 使用指定的文件名
                if not output_filename.endswith(out_ext):
                    output_filename = Path(output_filename).stem + out_ext
            else:
                output_filename = input_p.stem + out_ext
            
            if output_dir:
                output_path = str(Path(output_dir) / output_filename)
            else:
                output_path = str(input_p.parent / output_filename)
        
        if progress_callback:
            progress_callback(input_path, 0.1)
        
        result = decoder.decode(input_path, output_path)
        
        if progress_callback:
            progress_callback(input_path, 1.0)
        
        return result
    
    def convert_batch(
        self,
        files: List[str],
        output_dir: Optional[str] = None,
        max_workers: int = 4,
        progress_callback: Optional[Callable[[int, int, str, bool], None]] = None
    ) -> List[Tuple[str, bool, str, str]]:
        """
        批量转换文件
        
        Args:
            files: 文件路径列表
            output_dir: 输出目录
            max_workers: 最大并发数
            progress_callback: 进度回调 (completed, total, current_file, success)
            
        Returns:
            List[Tuple[str, bool, str, str]]: [(input_path, success, output_path, error), ...]
        """
        results = []
        total = len(files)
        completed = 0
        
        def convert_single(input_path: str) -> Tuple[str, bool, str, str]:
            success, output, error = self.convert_file(input_path, output_dir)
            return (input_path, success, output, error)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {executor.submit(convert_single, f): f for f in files}
            
            for future in as_completed(future_to_file):
                input_path = future_to_file[future]
                try:
                    result = future.result()
                    results.append(result)
                    
                    with self._lock:
                        completed += 1
                        if progress_callback:
                            progress_callback(completed, total, input_path, result[1])
                            
                except Exception as e:
                    results.append((input_path, False, "", str(e)))
                    
                    with self._lock:
                        completed += 1
                        if progress_callback:
                            progress_callback(completed, total, input_path, False)
        
        return results
    
    def scan_directory(
        self,
        directory: str,
        recursive: bool = True
    ) -> List[str]:
        """
        扫描目录中的支持文件
        
        Args:
            directory: 目录路径
            recursive: 是否递归扫描
            
        Returns:
            List[str]: 支持的文件路径列表
        """
        files = []
        directory = Path(directory)
        
        if not directory.exists():
            return files
        
        pattern = '**/*' if recursive else '*'
        
        for ext in self.SUPPORTED_EXTENSIONS:
            files.extend(str(f) for f in directory.glob(f'{pattern}{ext}'))
        
        return sorted(files)


def main():
    """测试入口"""
    import sys
    
    converter = MusicConverter()
    
    if len(sys.argv) < 2:
        print("用法: python converter.py <文件或目录>")
        print(f"支持的格式: {', '.join(MusicConverter.SUPPORTED_EXTENSIONS)}")
        return
    
    path = sys.argv[1]
    
    if os.path.isfile(path):
        success, output, error = converter.convert_file(path)
        if success:
            print(f"✓ 转换成功: {output}")
        else:
            print(f"✗ 转换失败: {error}")
    else:
        files = converter.scan_directory(path)
        print(f"找到 {len(files)} 个文件")
        
        def on_progress(completed, total, current, success):
            status = "✓" if success else "✗"
            print(f"[{completed}/{total}] {status} {Path(current).name}")
        
        results = converter.convert_batch(files, progress_callback=on_progress)
        
        success_count = sum(1 for r in results if r[1])
        print(f"\n完成: {success_count}/{len(results)} 成功")


if __name__ == '__main__':
    main()
