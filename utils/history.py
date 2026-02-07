"""
历史记录管理器
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class HistoryItem:
    """历史记录项"""
    input_path: str
    output_path: str
    timestamp: str
    success: bool
    error: str = ""
    title: str = ""
    artist: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HistoryItem':
        return cls(**data)


class HistoryManager:
    """历史记录管理器"""
    
    def __init__(self, history_file: Optional[str] = None):
        """
        初始化历史记录管理器
        
        Args:
            history_file: 历史记录文件路径，默认在用户目录下
        """
        if history_file is None:
            # 默认保存在用户目录的 .music_converter 文件夹下
            app_dir = Path.home() / '.music_converter'
            app_dir.mkdir(exist_ok=True)
            history_file = str(app_dir / 'history.json')
        
        self.history_file = history_file
        self._history: List[HistoryItem] = []
        self._load()
    
    def _load(self):
        """从文件加载历史记录"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._history = [HistoryItem.from_dict(item) for item in data]
        except Exception:
            self._history = []
    
    def _save(self):
        """保存历史记录到文件"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                data = [item.to_dict() for item in self._history]
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def add(
        self,
        input_path: str,
        output_path: str,
        success: bool,
        error: str = "",
        title: str = "",
        artist: str = ""
    ):
        """
        添加历史记录
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            success: 是否成功
            error: 错误信息
            title: 歌曲标题
            artist: 艺术家
        """
        item = HistoryItem(
            input_path=input_path,
            output_path=output_path,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            success=success,
            error=error,
            title=title,
            artist=artist,
        )
        
        # 添加到列表开头（最新的在前）
        self._history.insert(0, item)
        
        # 限制历史记录数量
        if len(self._history) > 1000:
            self._history = self._history[:1000]
        
        self._save()
    
    def get_all(self) -> List[HistoryItem]:
        """获取所有历史记录"""
        return self._history.copy()
    
    def get_recent(self, count: int = 50) -> List[HistoryItem]:
        """获取最近的历史记录"""
        return self._history[:count]
    
    def search(self, keyword: str) -> List[HistoryItem]:
        """
        搜索历史记录
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            匹配的历史记录列表
        """
        keyword = keyword.lower()
        results = []
        
        for item in self._history:
            if (keyword in item.input_path.lower() or
                keyword in item.output_path.lower() or
                keyword in item.title.lower() or
                keyword in item.artist.lower()):
                results.append(item)
        
        return results
    
    def clear(self):
        """清空历史记录"""
        self._history = []
        self._save()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计数据字典
        """
        total = len(self._history)
        success = sum(1 for item in self._history if item.success)
        failed = total - success
        
        return {
            'total': total,
            'success': success,
            'failed': failed,
            'success_rate': f"{(success / total * 100):.1f}%" if total > 0 else "0%",
        }
    
    def remove_item(self, index: int) -> bool:
        """
        删除指定索引的历史记录
        
        Args:
            index: 索引
            
        Returns:
            是否成功删除
        """
        if 0 <= index < len(self._history):
            del self._history[index]
            self._save()
            return True
        return False


def main():
    """测试入口"""
    manager = HistoryManager()
    
    # 添加测试记录
    manager.add(
        input_path="C:/Music/test.qmc0",
        output_path="C:/Music/test.mp3",
        success=True,
        title="测试歌曲",
        artist="测试艺术家"
    )
    
    # 显示统计
    stats = manager.get_statistics()
    print(f"统计: {stats}")
    
    # 显示最近记录
    recent = manager.get_recent(5)
    for item in recent:
        print(f"  {item.timestamp} - {item.title} by {item.artist}")


if __name__ == '__main__':
    main()
