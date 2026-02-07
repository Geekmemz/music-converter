"""
NCM Decoder - 网易云音乐加密格式解密模块
支持格式: .ncm
"""

import os
import json
import struct
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

try:
    from Crypto.Cipher import AES
except ImportError:
    from Cryptodome.Cipher import AES

# NCM 解密常量
NCM_CORE_KEY = bytes([
    0x68, 0x7A, 0x48, 0x52, 0x41, 0x6D, 0x73, 0x6F,
    0x35, 0x6B, 0x49, 0x6E, 0x62, 0x61, 0x78, 0x57
])

NCM_META_KEY = bytes([
    0x23, 0x31, 0x34, 0x6C, 0x6A, 0x6B, 0x5F, 0x21,
    0x5C, 0x5D, 0x26, 0x30, 0x55, 0x3C, 0x27, 0x28
])


class NCMDecoder:
    """网易云音乐 NCM 格式解密器"""
    
    SUPPORTED_EXTENSIONS = ('.ncm',)
    
    def __init__(self):
        self.core_key = NCM_CORE_KEY
        self.meta_key = NCM_META_KEY
    
    @staticmethod
    def is_supported(file_path: str) -> bool:
        """检查文件是否为支持的 NCM 格式"""
        ext = Path(file_path).suffix.lower()
        return ext == '.ncm'
    
    def decode(self, input_path: str, output_path: Optional[str] = None) -> Tuple[bool, str, str]:
        """
        解密 NCM 文件
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径（可选）
            
        Returns:
            Tuple[bool, str, str]: (成功, 输出路径, 错误信息)
        """
        try:
            input_path = Path(input_path)
            
            if not input_path.exists():
                return False, "", f"文件不存在: {input_path}"
            
            if not self.is_supported(str(input_path)):
                return False, "", f"不支持的格式: {input_path.suffix}"
            
            with open(input_path, 'rb') as f:
                # 验证文件头
                header = f.read(8)
                if header != b'CTENFDAM':
                    return False, "", "无效的 NCM 文件头"
                
                # 跳过2字节gap
                f.read(2)
                
                # 读取并解密 RC4 密钥
                key_length = struct.unpack('<I', f.read(4))[0]
                key_data = bytearray(f.read(key_length))
                
                for i in range(len(key_data)):
                    key_data[i] ^= 0x64
                
                cryptor = AES.new(self.core_key, AES.MODE_ECB)
                key_data = cryptor.decrypt(bytes(key_data))
                key_data = key_data[17:]  # 去除 "neteasecloudmusic"
                key_data = key_data[:-key_data[-1]]  # 去除 PKCS7 padding
                
                # 构建 RC4 密钥盒
                key_box = self._build_key_box(key_data)
                
                # 读取并解密元数据
                meta_length = struct.unpack('<I', f.read(4))[0]
                metadata = {}
                file_format = 'mp3'
                
                if meta_length > 0:
                    meta_data = bytearray(f.read(meta_length))
                    for i in range(len(meta_data)):
                        meta_data[i] ^= 0x63
                    
                    # Base64 解码
                    import base64
                    meta_data = base64.b64decode(bytes(meta_data[22:]))
                    
                    cryptor = AES.new(self.meta_key, AES.MODE_ECB)
                    meta_data = cryptor.decrypt(meta_data)
                    meta_data = meta_data[6:]  # 去除 "music:"
                    meta_data = meta_data[:-meta_data[-1]]  # 去除 PKCS7 padding
                    
                    try:
                        metadata = json.loads(meta_data.decode('utf-8'))
                        file_format = metadata.get('format', 'mp3')
                    except:
                        pass
                
                # 跳过 CRC32 和 gap
                f.read(4)  # CRC32
                f.read(5)  # gap
                
                # 读取封面图片
                image_size = struct.unpack('<I', f.read(4))[0]
                image_data = f.read(image_size) if image_size > 0 else None
                
                # 读取并解密音频数据
                audio_data = bytearray(f.read())
                
                for i in range(len(audio_data)):
                    j = (i + 1) & 0xFF
                    audio_data[i] ^= key_box[(key_box[j] + key_box[(key_box[j] + j) & 0xFF]) & 0xFF]
            
            # 确定输出路径
            if output_path is None:
                output_path = input_path.with_suffix(f'.{file_format}')
            else:
                output_path = Path(output_path)
            
            # 确保输出目录存在
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 写入输出文件
            with open(output_path, 'wb') as f:
                f.write(bytes(audio_data))
            
            # 尝试写入元数据
            self._write_metadata(str(output_path), metadata, image_data)
            
            return True, str(output_path), ""
            
        except Exception as e:
            return False, "", str(e)
    
    def _build_key_box(self, key: bytes) -> list:
        """构建 RC4 密钥盒"""
        key_box = list(range(256))
        key_len = len(key)
        
        j = 0
        for i in range(256):
            j = (key_box[i] + j + key[i % key_len]) & 0xFF
            key_box[i], key_box[j] = key_box[j], key_box[i]
        
        return key_box
    
    def _write_metadata(self, file_path: str, metadata: dict, image_data: Optional[bytes] = None):
        """写入 ID3 标签和封面"""
        try:
            from mutagen.mp3 import MP3
            from mutagen.flac import FLAC
            from mutagen.id3 import ID3, TIT2, TPE1, TALB, APIC
            
            ext = Path(file_path).suffix.lower()
            
            if ext == '.mp3':
                try:
                    audio = MP3(file_path, ID3=ID3)
                except:
                    audio = MP3(file_path)
                    audio.add_tags()
                
                if metadata.get('musicName'):
                    audio.tags.add(TIT2(encoding=3, text=metadata['musicName']))
                
                if metadata.get('artist'):
                    artists = metadata['artist']
                    if isinstance(artists, list):
                        artists = '/'.join([a[0] if isinstance(a, list) else str(a) for a in artists])
                    audio.tags.add(TPE1(encoding=3, text=artists))
                
                if metadata.get('album'):
                    audio.tags.add(TALB(encoding=3, text=metadata['album']))
                
                if image_data:
                    audio.tags.add(APIC(
                        encoding=3,
                        mime='image/jpeg',
                        type=3,
                        desc='Cover',
                        data=image_data
                    ))
                
                audio.save()
                
            elif ext == '.flac':
                audio = FLAC(file_path)
                
                if metadata.get('musicName'):
                    audio['title'] = metadata['musicName']
                
                if metadata.get('artist'):
                    artists = metadata['artist']
                    if isinstance(artists, list):
                        artists = '/'.join([a[0] if isinstance(a, list) else str(a) for a in artists])
                    audio['artist'] = artists
                
                if metadata.get('album'):
                    audio['album'] = metadata['album']
                
                if image_data:
                    from mutagen.flac import Picture
                    picture = Picture()
                    picture.type = 3
                    picture.mime = 'image/jpeg'
                    picture.desc = 'Cover'
                    picture.data = image_data
                    audio.add_picture(picture)
                
                audio.save()
                
        except ImportError:
            pass  # mutagen 未安装，跳过元数据写入
        except Exception:
            pass  # 元数据写入失败，但音频解密成功
    
    def get_metadata(self, input_path: str) -> Dict[str, Any]:
        """
        从 NCM 文件读取元数据（不解密整个文件）
        
        Returns:
            dict: 包含 title, artist, album 等信息
        """
        try:
            with open(input_path, 'rb') as f:
                header = f.read(8)
                if header != b'CTENFDAM':
                    return {}
                
                f.read(2)
                
                key_length = struct.unpack('<I', f.read(4))[0]
                key_data = bytearray(f.read(key_length))
                
                for i in range(len(key_data)):
                    key_data[i] ^= 0x64
                
                cryptor = AES.new(self.core_key, AES.MODE_ECB)
                key_data = cryptor.decrypt(bytes(key_data))
                
                meta_length = struct.unpack('<I', f.read(4))[0]
                
                if meta_length > 0:
                    meta_data = bytearray(f.read(meta_length))
                    for i in range(len(meta_data)):
                        meta_data[i] ^= 0x63
                    
                    import base64
                    meta_data = base64.b64decode(bytes(meta_data[22:]))
                    
                    cryptor = AES.new(self.meta_key, AES.MODE_ECB)
                    meta_data = cryptor.decrypt(meta_data)
                    meta_data = meta_data[6:]
                    meta_data = meta_data[:-meta_data[-1]]
                    
                    metadata = json.loads(meta_data.decode('utf-8'))
                    
                    artists = metadata.get('artist', [])
                    if isinstance(artists, list):
                        artists = '/'.join([a[0] if isinstance(a, list) else str(a) for a in artists])
                    
                    return {
                        'title': metadata.get('musicName', ''),
                        'artist': artists,
                        'album': metadata.get('album', ''),
                        'format': metadata.get('format', 'mp3'),
                    }
                    
        except Exception:
            pass
        
        # 从文件名解析
        path = Path(input_path)
        filename = path.stem
        
        if ' - ' in filename:
            parts = filename.split(' - ', 1)
            return {
                'artist': parts[0].strip(),
                'title': parts[1].strip(),
                'album': '',
                'format': 'mp3',
            }
        
        return {
            'artist': '',
            'title': filename,
            'album': '',
            'format': 'mp3',
        }


def main():
    """测试入口"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python ncm_decoder.py <ncm文件>")
        return
    
    decoder = NCMDecoder()
    success, output, error = decoder.decode(sys.argv[1])
    
    if success:
        print(f"解密成功: {output}")
    else:
        print(f"解密失败: {error}")


if __name__ == '__main__':
    main()
