"""
标题格式转换器
"""

import re
from typing import Dict, Any, Optional
from pathlib import Path


class TitleFormatter:
    """标题格式转换器"""
    
    # 预定义的格式模板
    TEMPLATES = {
        'artist_title': '{artist} - {title}',
        'title_artist': '{title} - {artist}',
        'title_only': '{title}',
        'artist_album_title': '{artist} - {album} - {title}',
        'album_artist_title': '{album} - {artist} - {title}',
    }
    
    # 模板显示名称（中文）
    TEMPLATE_NAMES = {
        'artist_title': '艺术家 - 标题',
        'title_artist': '标题 - 艺术家',
        'title_only': '仅标题',
        'artist_album_title': '艺术家 - 专辑 - 标题',
        'album_artist_title': '专辑 - 艺术家 - 标题',
    }
    
    def __init__(self, template: str = 'artist_title'):
        """
        初始化格式转换器
        
        Args:
            template: 模板名称或自定义模板字符串
        """
        self.set_template(template)
    
    def set_template(self, template: str):
        """
        设置模板
        
        Args:
            template: 模板名称或自定义模板字符串
        """
        if template in self.TEMPLATES:
            self._template = self.TEMPLATES[template]
            self._template_name = template
        else:
            self._template = template
            self._template_name = 'custom'
    
    def get_template(self) -> str:
        """获取当前模板"""
        return self._template
    
    def get_template_name(self) -> str:
        """获取当前模板名称"""
        return self._template_name
    
    @classmethod
    def get_available_templates(cls) -> Dict[str, str]:
        """获取所有可用模板"""
        return cls.TEMPLATE_NAMES.copy()
    
    def format(
        self,
        title: str = "",
        artist: str = "",
        album: str = "",
        **kwargs
    ) -> str:
        """
        格式化标题
        
        Args:
            title: 歌曲标题
            artist: 艺术家
            album: 专辑名
            **kwargs: 其他字段
            
        Returns:
            格式化后的文件名（不含扩展名）
        """
        # 默认值处理
        if not title:
            title = "未知标题"
        if not artist:
            artist = "未知艺术家"
        if not album:
            album = "未知专辑"
        
        # 替换模板中的占位符
        result = self._template
        result = result.replace('{title}', title)
        result = result.replace('{artist}', artist)
        result = result.replace('{album}', album)
        
        # 处理额外的占位符
        for key, value in kwargs.items():
            result = result.replace(f'{{{key}}}', str(value))
        
        # 清理文件名中的非法字符
        result = self._sanitize_filename(result)
        
        return result
    
    def format_from_metadata(self, metadata: Dict[str, Any]) -> str:
        """
        从元数据格式化标题
        
        Args:
            metadata: 元数据字典
            
        Returns:
            格式化后的文件名
        """
        return self.format(
            title=metadata.get('title', ''),
            artist=metadata.get('artist', ''),
            album=metadata.get('album', ''),
        )
    
    def format_output_path(
        self,
        input_path: str,
        output_dir: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        extension: Optional[str] = None
    ) -> str:
        """
        生成完整的输出路径
        
        Args:
            input_path: 输入文件路径
            output_dir: 输出目录（可选）
            metadata: 元数据（可选）
            extension: 输出扩展名（可选）
            
        Returns:
            完整的输出文件路径
        """
        input_p = Path(input_path)
        
        # 确定输出目录
        if output_dir:
            out_dir = Path(output_dir)
        else:
            out_dir = input_p.parent
        
        # 确定扩展名
        if extension is None:
            extension = '.mp3'
        if not extension.startswith('.'):
            extension = '.' + extension
        
        # 确定文件名
        if metadata:
            filename = self.format_from_metadata(metadata)
        else:
            filename = input_p.stem
        
        return str(out_dir / (filename + extension))
    
    @staticmethod
    def _sanitize_filename(filename: str) -> str:
        """
        清理文件名中的非法字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            清理后的文件名
        """
        # Windows 文件名非法字符
        illegal_chars = r'<>:"/\|?*'
        
        for char in illegal_chars:
            filename = filename.replace(char, '_')
        
        # 移除首尾空格和点
        filename = filename.strip(' .')
        
        # 限制长度
        if len(filename) > 200:
            filename = filename[:200]
        
        return filename
    
    @staticmethod
    def parse_filename(filename: str) -> Dict[str, str]:
        """
        尝试从文件名解析元数据
        
        Args:
            filename: 文件名（不含扩展名）
            
        Returns:
            解析出的元数据
        """
        result = {
            'title': filename,
            'artist': '',
            'album': '',
        }
        
        # 尝试解析常见格式
        patterns = [
            # 艺术家 - 标题
            r'^(.+?)\s*-\s*(.+)$',
            # [艺术家] 标题
            r'^\[(.+?)\]\s*(.+)$',
            # 艺术家 - 专辑 - 标题
            r'^(.+?)\s*-\s*(.+?)\s*-\s*(.+)$',
        ]
        
        # 三段式: 艺术家 - 专辑 - 标题
        match = re.match(patterns[2], filename)
        if match:
            result['artist'] = match.group(1).strip()
            result['album'] = match.group(2).strip()
            result['title'] = match.group(3).strip()
            return result
        
        # 两段式: 艺术家 - 标题
        match = re.match(patterns[0], filename)
        if match:
            result['artist'] = match.group(1).strip()
            result['title'] = match.group(2).strip()
            return result
        
        # [艺术家] 标题
        match = re.match(patterns[1], filename)
        if match:
            result['artist'] = match.group(1).strip()
            result['title'] = match.group(2).strip()
            return result
        
        return result


def main():
    """测试入口"""
    formatter = TitleFormatter('artist_title')
    
    # 测试格式化
    result = formatter.format(
        title="晴天",
        artist="周杰伦",
        album="叶惠美"
    )
    print(f"格式化结果: {result}")
    
    # 测试解析
    parsed = TitleFormatter.parse_filename("周杰伦 - 晴天")
    print(f"解析结果: {parsed}")
    
    # 显示所有模板
    print("\n可用模板:")
    for key, name in TitleFormatter.TEMPLATE_NAMES.items():
        print(f"  {key}: {name}")


if __name__ == '__main__':
    main()
