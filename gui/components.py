"""
GUI 组件
"""

import customtkinter as ctk
from pathlib import Path
from typing import List, Callable, Optional, Dict, Any
import tkinter as tk
from tkinter import filedialog

from .themes import COLORS, FONTS, SPACING, RADIUS, get_font


class DragDropFrame(ctk.CTkFrame):
    """支持拖拽的文件区域"""
    
    def __init__(
        self,
        master,
        on_files_dropped: Callable[[List[str]], None] = None,
        on_click: Callable[[], None] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.on_files_dropped = on_files_dropped
        self.on_click = on_click
        
        self.configure(
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['lg'],
        )
        
        # 内容区域
        self.content_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.content_frame.pack(expand=True, fill='both', padx=2, pady=2)
        
        # 图标
        self.icon_label = ctk.CTkLabel(
            self.content_frame,
            text='🎵',
            font=get_font('3xl'),
            text_color=COLORS['text_secondary'],
        )
        self.icon_label.pack(pady=(SPACING['2xl'], SPACING['md']))
        
        # 主文本
        self.main_label = ctk.CTkLabel(
            self.content_frame,
            text='拖拽文件到此处',
            font=get_font('lg', bold=True),
            text_color=COLORS['text_primary'],
        )
        self.main_label.pack(pady=SPACING['sm'])
        
        # 副文本
        self.sub_label = ctk.CTkLabel(
            self.content_frame,
            text='支持 QMC、NCM 格式 | 点击选择文件',
            font=get_font('sm'),
            text_color=COLORS['text_muted'],
        )
        self.sub_label.pack(pady=SPACING['xs'])
        
        # 绑定点击事件
        for widget in [self, self.content_frame, self.icon_label, self.main_label, self.sub_label]:
            widget.bind('<Button-1>', self._on_click)
            widget.bind('<Enter>', self._on_enter)
            widget.bind('<Leave>', self._on_leave)
    
    def _on_click(self, event=None):
        if self.on_click:
            self.on_click()
    
    def _on_enter(self, event=None):
        self.configure(fg_color=COLORS['bg_light'])
    
    def _on_leave(self, event=None):
        self.configure(fg_color=COLORS['bg_medium'])
    
    def set_highlight(self, highlight: bool):
        """设置高亮状态（拖拽进入时）"""
        if highlight:
            self.configure(fg_color=COLORS['primary'])
        else:
            self.configure(fg_color=COLORS['bg_medium'])


class FileListItem(ctk.CTkFrame):
    """文件列表项"""
    
    def __init__(
        self,
        master,
        file_path: str,
        status: str = 'pending',
        on_remove: Callable[[str], None] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.file_path = file_path
        self.status = status
        self.on_remove = on_remove
        
        self.configure(
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['md'],
            height=50,
        )
        
        # 状态图标
        self.status_label = ctk.CTkLabel(
            self,
            text=self._get_status_icon(),
            font=get_font('md'),
            width=30,
        )
        self.status_label.pack(side='left', padx=(SPACING['md'], SPACING['sm']))
        
        # 文件名
        filename = Path(file_path).name
        self.name_label = ctk.CTkLabel(
            self,
            text=filename,
            font=get_font('md'),
            text_color=COLORS['text_primary'],
            anchor='w',
        )
        self.name_label.pack(side='left', fill='x', expand=True, padx=SPACING['sm'])
        
        # 删除按钮
        self.remove_btn = ctk.CTkButton(
            self,
            text='✕',
            width=30,
            height=30,
            fg_color='transparent',
            hover_color=COLORS['error_bg'],
            text_color=COLORS['text_muted'],
            font=get_font('sm'),
            command=self._on_remove,
        )
        self.remove_btn.pack(side='right', padx=SPACING['sm'])
    
    def _get_status_icon(self) -> str:
        icons = {
            'pending': '○',
            'converting': '◐',
            'success': '✓',
            'failed': '✗',
        }
        return icons.get(self.status, '○')
    
    def _get_status_color(self) -> str:
        colors = {
            'pending': COLORS['text_muted'],
            'converting': COLORS['primary'],
            'success': COLORS['success'],
            'failed': COLORS['error'],
        }
        return colors.get(self.status, COLORS['text_muted'])
    
    def set_status(self, status: str):
        self.status = status
        self.status_label.configure(
            text=self._get_status_icon(),
            text_color=self._get_status_color(),
        )
    
    def _on_remove(self):
        if self.on_remove:
            self.on_remove(self.file_path)


class FileListFrame(ctk.CTkScrollableFrame):
    """文件列表面板"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.configure(
            fg_color=COLORS['bg_dark'],
            corner_radius=RADIUS['lg'],
        )
        
        self.file_items: Dict[str, FileListItem] = {}
    
    def add_file(self, file_path: str):
        """添加文件"""
        if file_path in self.file_items:
            return
        
        item = FileListItem(
            self,
            file_path=file_path,
            on_remove=self.remove_file,
        )
        item.pack(fill='x', pady=SPACING['xs'], padx=SPACING['xs'])
        
        self.file_items[file_path] = item
    
    def remove_file(self, file_path: str):
        """移除文件"""
        if file_path in self.file_items:
            self.file_items[file_path].destroy()
            del self.file_items[file_path]
    
    def clear_all(self):
        """清空所有文件"""
        for item in self.file_items.values():
            item.destroy()
        self.file_items.clear()
    
    def get_files(self) -> List[str]:
        """获取所有文件路径"""
        return list(self.file_items.keys())
    
    def set_file_status(self, file_path: str, status: str):
        """设置文件状态"""
        if file_path in self.file_items:
            self.file_items[file_path].set_status(status)


class SettingsFrame(ctk.CTkFrame):
    """设置面板"""
    
    def __init__(
        self,
        master,
        on_output_dir_change: Callable[[str], None] = None,
        on_format_change: Callable[[str], None] = None,
        on_title_template_change: Callable[[str], None] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.on_output_dir_change = on_output_dir_change
        self.on_format_change = on_format_change
        self.on_title_template_change = on_title_template_change
        
        self.configure(
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['lg'],
        )
        
        self.output_dir = ''
        
        self._create_widgets()
    
    def _create_widgets(self):
        # 标题
        title = ctk.CTkLabel(
            self,
            text='⚙️ 输出设置',
            font=get_font('lg', bold=True),
            text_color=COLORS['text_primary'],
        )
        title.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['md']))
        
        # 输出格式
        format_label = ctk.CTkLabel(
            self,
            text='输出格式',
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        format_label.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['md'], SPACING['xs']))
        
        self.format_var = ctk.StringVar(value='auto')
        self.format_menu = ctk.CTkOptionMenu(
            self,
            values=['自动检测', 'MP3', 'FLAC'],
            variable=self.format_var,
            command=self._on_format_change,
            fg_color=COLORS['bg_light'],
            button_color=COLORS['primary'],
            button_hover_color=COLORS['primary_hover'],
            dropdown_fg_color=COLORS['bg_light'],
            dropdown_hover_color=COLORS['primary'],
        )
        self.format_menu.pack(fill='x', padx=SPACING['lg'], pady=SPACING['xs'])
        
        # 输出目录
        dir_label = ctk.CTkLabel(
            self,
            text='输出目录',
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        dir_label.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['xs']))
        
        dir_frame = ctk.CTkFrame(self, fg_color='transparent')
        dir_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['xs'])
        
        self.dir_entry = ctk.CTkEntry(
            dir_frame,
            placeholder_text='与源文件相同目录',
            fg_color=COLORS['bg_light'],
            border_color=COLORS['border'],
            text_color=COLORS['text_primary'],
        )
        self.dir_entry.pack(side='left', fill='x', expand=True)
        
        self.dir_btn = ctk.CTkButton(
            dir_frame,
            text='📁',
            width=40,
            fg_color=COLORS['bg_light'],
            hover_color=COLORS['bg_hover'],
            command=self._select_output_dir,
        )
        self.dir_btn.pack(side='right', padx=(SPACING['xs'], 0))
        
        # 标题格式
        title_label = ctk.CTkLabel(
            self,
            text='文件名格式',
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        title_label.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['xs']))
        
        self.title_var = ctk.StringVar(value='艺术家 - 标题')
        self.title_menu = ctk.CTkOptionMenu(
            self,
            values=['艺术家 - 标题', '标题 - 艺术家', '仅标题', '保持原文件名'],
            variable=self.title_var,
            command=self._on_title_change,
            fg_color=COLORS['bg_light'],
            button_color=COLORS['primary'],
            button_hover_color=COLORS['primary_hover'],
            dropdown_fg_color=COLORS['bg_light'],
            dropdown_hover_color=COLORS['primary'],
        )
        self.title_menu.pack(fill='x', padx=SPACING['lg'], pady=SPACING['xs'])
    
    def _select_output_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir = directory
            self.dir_entry.delete(0, 'end')
            self.dir_entry.insert(0, directory)
            if self.on_output_dir_change:
                self.on_output_dir_change(directory)
    
    def _on_format_change(self, value):
        if self.on_format_change:
            format_map = {'自动检测': 'auto', 'MP3': 'mp3', 'FLAC': 'flac'}
            self.on_format_change(format_map.get(value, 'auto'))
    
    def _on_title_change(self, value):
        if self.on_title_template_change:
            template_map = {
                '艺术家 - 标题': 'artist_title',
                '标题 - 艺术家': 'title_artist',
                '仅标题': 'title_only',
                '保持原文件名': 'original',
            }
            self.on_title_template_change(template_map.get(value, 'artist_title'))
    
    def get_output_dir(self) -> str:
        return self.dir_entry.get() or None
    
    def get_format(self) -> str:
        format_map = {'自动检测': 'auto', 'MP3': 'mp3', 'FLAC': 'flac'}
        return format_map.get(self.format_var.get(), 'auto')
    
    def get_title_template(self) -> str:
        template_map = {
            '艺术家 - 标题': 'artist_title',
            '标题 - 艺术家': 'title_artist',
            '仅标题': 'title_only',
            '保持原文件名': 'original',
        }
        return template_map.get(self.title_var.get(), 'artist_title')


class HistoryFrame(ctk.CTkFrame):
    """历史记录面板"""
    
    def __init__(
        self,
        master,
        history_manager=None,
        on_item_click: Callable[[dict], None] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.history_manager = history_manager
        self.on_item_click = on_item_click
        
        self.configure(
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['lg'],
        )
        
        self._create_widgets()
    
    def _create_widgets(self):
        # 标题
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])
        
        title = ctk.CTkLabel(
            header,
            text='📜 历史记录',
            font=get_font('lg', bold=True),
            text_color=COLORS['text_primary'],
        )
        title.pack(side='left')
        
        clear_btn = ctk.CTkButton(
            header,
            text='清空',
            width=50,
            height=28,
            fg_color='transparent',
            hover_color=COLORS['error_bg'],
            text_color=COLORS['text_muted'],
            font=get_font('sm'),
            command=self._clear_history,
        )
        clear_btn.pack(side='right')
        
        # 列表
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color='transparent',
        )
        self.list_frame.pack(fill='both', expand=True, padx=SPACING['sm'], pady=(0, SPACING['lg']))
        
        self.refresh()
    
    def refresh(self):
        """刷新历史记录"""
        # 清空现有内容
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        if not self.history_manager:
            return
        
        # 加载历史记录
        items = self.history_manager.get_recent(50)
        
        if not items:
            empty_label = ctk.CTkLabel(
                self.list_frame,
                text='暂无记录',
                font=get_font('sm'),
                text_color=COLORS['text_muted'],
            )
            empty_label.pack(pady=SPACING['xl'])
            return
        
        for item in items:
            self._create_history_item(item)
    
    def _create_history_item(self, item):
        """创建历史记录项"""
        frame = ctk.CTkFrame(
            self.list_frame,
            fg_color=COLORS['bg_light'],
            corner_radius=RADIUS['sm'],
            height=45,
        )
        frame.pack(fill='x', pady=SPACING['xs'])
        frame.pack_propagate(False)
        
        # 状态图标
        icon = '✓' if item.success else '✗'
        color = COLORS['success'] if item.success else COLORS['error']
        
        icon_label = ctk.CTkLabel(
            frame,
            text=icon,
            font=get_font('md'),
            text_color=color,
            width=30,
        )
        icon_label.pack(side='left', padx=SPACING['sm'])
        
        # 文件名
        display_name = item.title or Path(item.input_path).stem
        name_label = ctk.CTkLabel(
            frame,
            text=display_name,
            font=get_font('sm'),
            text_color=COLORS['text_primary'],
            anchor='w',
        )
        name_label.pack(side='left', fill='x', expand=True)
        
        # 时间
        time_label = ctk.CTkLabel(
            frame,
            text=item.timestamp.split(' ')[0],
            font=get_font('xs'),
            text_color=COLORS['text_muted'],
        )
        time_label.pack(side='right', padx=SPACING['sm'])
    
    def _clear_history(self):
        """清空历史记录"""
        if self.history_manager:
            self.history_manager.clear()
            self.refresh()


class ProgressBar(ctk.CTkFrame):
    """进度条组件"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.configure(
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['md'],
            height=60,
        )
        
        # 进度条
        self.progress = ctk.CTkProgressBar(
            self,
            progress_color=COLORS['primary'],
            fg_color=COLORS['bg_light'],
            height=8,
            corner_radius=RADIUS['full'],
        )
        self.progress.pack(fill='x', padx=SPACING['lg'], pady=(SPACING['md'], SPACING['sm']))
        self.progress.set(0)
        
        # 状态文本
        self.status_label = ctk.CTkLabel(
            self,
            text='准备就绪',
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        self.status_label.pack(padx=SPACING['lg'], pady=(0, SPACING['md']))
    
    def set_progress(self, value: float, text: str = None):
        """设置进度"""
        self.progress.set(value)
        if text:
            self.status_label.configure(text=text)
    
    def reset(self):
        """重置进度条"""
        self.progress.set(0)
        self.status_label.configure(text='准备就绪')
