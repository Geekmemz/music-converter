"""
QMC Decoder - QQ音乐加密格式解密模块
支持格式: .qmc0, .qmc3, .qmcflac, .qmcogg, .mflac, .mflac0, .mgg, .mgg1
"""

import os
from pathlib import Path
from typing import Optional, Tuple

# QMC 解密密钥表
QMC_KEY = bytes([
    0x77, 0x48, 0x32, 0x73, 0xDE, 0xF2, 0xC0, 0xC8,
    0x95, 0xEC, 0x30, 0xB2, 0x51, 0xC3, 0xE1, 0xA0,
    0x9E, 0xE6, 0x9D, 0xCF, 0xFA, 0x7F, 0x14, 0xD1,
    0xCE, 0xB8, 0xDC, 0xC3, 0x4A, 0x67, 0x93, 0xD6,
    0x28, 0xC2, 0x91, 0x70, 0xCA, 0x8D, 0xA2, 0xA4,
    0xF0, 0x08, 0x61, 0x90, 0x7E, 0x6F, 0xA2, 0xE0,
    0xEB, 0xAE, 0x3E, 0xB6, 0x67, 0xC7, 0x92, 0xF4,
    0x91, 0xB5, 0xF6, 0x6C, 0x5E, 0x84, 0x40, 0xF7,
    0xF3, 0x1B, 0x02, 0x7F, 0xD5, 0xAB, 0x41, 0x89,
    0x28, 0xF4, 0x25, 0xCC, 0x52, 0x11, 0xAD, 0x43,
    0x68, 0xA6, 0x41, 0x8B, 0x84, 0xB5, 0xFF, 0x2C,
    0x92, 0x4A, 0x26, 0xD8, 0x47, 0x6A, 0x7C, 0x95,
    0x61, 0xCC, 0xE6, 0xCB, 0xBB, 0x3F, 0x47, 0x58,
    0x89, 0x75, 0xC3, 0x75, 0xA1, 0xD9, 0xAF, 0xCC,
    0x08, 0x73, 0x17, 0xDC, 0xAA, 0x9A, 0xA2, 0x16,
    0x41, 0xD8, 0xA2, 0x06, 0xC6, 0x8B, 0xFC, 0x66,
    0x34, 0x9F, 0xCF, 0x18, 0x23, 0xA0, 0x0A, 0x74,
    0xE7, 0x04, 0x27, 0xE0, 0xA4, 0x42, 0x59, 0x32,
    0x3D, 0x56, 0xE9, 0x27, 0xE8, 0x36, 0x14, 0xEC,
    0xA5, 0x0D, 0x6B, 0x49, 0x33, 0xCC, 0xE2, 0x54,
    0x27, 0x53, 0x9B, 0x37, 0xC5, 0x00, 0xDF, 0xD4,
    0xF5, 0x16, 0x83, 0x40, 0x41, 0x99, 0xBC, 0x91,
    0xA1, 0x31, 0x84, 0x32, 0x30, 0x98, 0x5B, 0x8C,
    0xD5, 0x05, 0x5E, 0x17, 0xBB, 0xEF, 0x73, 0x87,
    0x8F, 0x56, 0xD5, 0xF5, 0xEB, 0xB4, 0x10, 0xF4,
    0xAD, 0x22, 0xF5, 0xE5, 0xE2, 0x0D, 0x66, 0x88,
    0x22, 0xF9, 0x85, 0x1E, 0xB7, 0x1B, 0xF0, 0xD3,
    0xD9, 0xFC, 0x19, 0x54, 0x3E, 0x7C, 0x53, 0xE3,
    0x6D, 0x58, 0x97, 0xBF, 0x35, 0x7D, 0x7C, 0xCE,
    0xBE, 0xCA, 0x11, 0xAE, 0x84, 0x74, 0x2D, 0x90,
    0xD0, 0x5A, 0x2C, 0x04, 0x86, 0xCA, 0x40, 0x00,
    0x4D, 0x11, 0xD1, 0xC1, 0x69, 0x4B, 0x6A, 0x19,
])

# 格式到输出扩展名的映射
FORMAT_MAP = {
    '.qmc0': '.mp3',
    '.qmc2': '.ogg',
    '.qmc3': '.mp3',
    '.qmcflac': '.flac',
    '.qmcogg': '.ogg',
    '.mflac': '.flac',
    '.mflac0': '.flac',
    '.mgg': '.ogg',
    '.mgg1': '.ogg',
    '.mgg0': '.ogg',
}


class QMCDecoder:
    """QQ音乐 QMC 格式解密器"""
    
    SUPPORTED_EXTENSIONS = tuple(FORMAT_MAP.keys())
    
    def __init__(self):
        self.key = QMC_KEY
    
    @staticmethod
    def is_supported(file_path: str) -> bool:
        """检查文件是否为支持的 QMC 格式"""
        ext = Path(file_path).suffix.lower()
        return ext in FORMAT_MAP
    
    @staticmethod
    def get_output_extension(file_path: str) -> str:
        """根据输入格式获取输出扩展名"""
        ext = Path(file_path).suffix.lower()
        return FORMAT_MAP.get(ext, '.mp3')
    
    def decode(self, input_path: str, output_path: Optional[str] = None) -> Tuple[bool, str, str]:
        """
        解密 QMC 文件
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（可选，默认与输入同目录）
            
        Returns:
            Tuple[bool, str, str]: (成功, 输出路径, 错误信息)
        """
        try:
            input_path = Path(input_path)
            
            if not input_path.exists():
                return False, "", f"文件不存在: {input_path}"
            
            if not self.is_supported(str(input_path)):
                return False, "", f"不支持的格式: {input_path.suffix}"
            
            # 确定输出路径
            if output_path is None:
                out_ext = self.get_output_extension(str(input_path))
                output_path = input_path.with_suffix(out_ext)
            else:
                output_path = Path(output_path)
            
            # 确保输出目录存在
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 读取并解密
            with open(input_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self._decrypt(encrypted_data)
            
            # 写入输出文件
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            return True, str(output_path), ""
            
        except Exception as e:
            return False, "", str(e)
    
    def _decrypt(self, data: bytes) -> bytes:
        """解密数据"""
        result = bytearray(len(data))
        key_len = len(self.key)
        
        for i, byte in enumerate(data):
            # 使用密钥表进行异或解密
            result[i] = byte ^ self.key[i % key_len]
        
        return bytes(result)
    
    def get_metadata(self, input_path: str) -> dict:
        """
        尝试从文件名提取元数据
        
        Returns:
            dict: 包含 title, artist 等信息
        """
        path = Path(input_path)
        filename = path.stem
        
        # 尝试解析 "艺术家 - 标题" 格式
        if ' - ' in filename:
            parts = filename.split(' - ', 1)
            return {
                'artist': parts[0].strip(),
                'title': parts[1].strip(),
                'album': '',
            }
        
        return {
            'artist': '',
            'title': filename,
            'album': '',
        }


def main():
    """测试入口"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python qmc_decoder.py <qmc文件>")
        return
    
    decoder = QMCDecoder()
    success, output, error = decoder.decode(sys.argv[1])
    
    if success:
        print(f"解密成功: {output}")
    else:
        print(f"解密失败: {error}")


if __name__ == '__main__':
    main()
