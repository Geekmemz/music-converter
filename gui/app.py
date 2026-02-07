"""
主应用程序窗口
"""

import customtkinter as ctk
import threading
import os
from pathlib import Path
from tkinter import filedialog
from typing import List, Optional

from .themes import COLORS, FONTS, SPACING, RADIUS, WINDOW, get_font
from .components import (
    DragDropFrame,
    FileListFrame,
    SettingsFrame,
    HistoryFrame,
    ProgressBar,
)

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.converter import MusicConverter
from utils.history import HistoryManager
from utils.title_formatter import TitleFormatter

# 尝试导入 tkinterdnd2
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False
    TkinterDnD = None


class MusicConverterApp(ctk.CTk):
    """音乐格式转换器主应用"""
    
    def __init__(self):
        super().__init__()
        
        # 设置主题
        ctk.set_appearance_mode('dark')
        ctk.set_default_color_theme('blue')
        
        # 窗口配置
        self.title('🎵 音乐格式转换器 - QQ音乐 / 网易云')
        self.geometry(f"{WINDOW['default_width']}x{WINDOW['default_height']}")
        self.minsize(WINDOW['min_width'], WINDOW['min_height'])
        self.configure(fg_color=COLORS['bg_dark'])
        
        # 初始化组件
        self.converter = MusicConverter()
        self.history_manager = HistoryManager()
        self.title_formatter = TitleFormatter()
        
        # 状态变量
        self.output_dir: Optional[str] = None
        self.output_format: str = 'auto'
        self.title_template: str = 'artist_title'
        self.is_converting: bool = False
        
        # 创建界面
        self._create_ui()
        
        # 绑定拖拽事件（需要 tkinterdnd2）
        self._setup_drag_drop()
    
    def _create_ui(self):
        """创建用户界面"""
        # 顶部标题栏
        self._create_header()
        
        # 主内容区域
        self.main_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.main_frame.pack(fill='both', expand=True, padx=SPACING['xl'], pady=SPACING['lg'])
        
        # 左侧面板 (历史记录)
        self._create_left_panel()
        
        # 中间面板 (文件列表)
        self._create_center_panel()
        
        # 右侧面板 (设置)
        self._create_right_panel()
        
        # 底部操作栏
        self._create_footer()
    
    def _create_header(self):
        """创建顶部标题栏"""
        header = ctk.CTkFrame(self, fg_color=COLORS['bg_medium'], height=70)
        header.pack(fill='x', padx=SPACING['xl'], pady=(SPACING['lg'], 0))
        header.pack_propagate(False)
        
        # 左侧标题
        title_frame = ctk.CTkFrame(header, fg_color='transparent')
        title_frame.pack(side='left', padx=SPACING['xl'], pady=SPACING['md'])
        
        title = ctk.CTkLabel(
            title_frame,
            text='🎵 音乐格式转换器',
            font=get_font('xl', bold=True),
            text_color=COLORS['text_primary'],
        )
        title.pack(side='left')
        
        subtitle = ctk.CTkLabel(
            title_frame,
            text='   QQ音乐 / 网易云 → MP3 / FLAC',
            font=get_font('sm'),
            text_color=COLORS['text_muted'],
        )
        subtitle.pack(side='left', padx=(SPACING['md'], 0))
        
        # 右侧统计
        stats_frame = ctk.CTkFrame(header, fg_color='transparent')
        stats_frame.pack(side='right', padx=SPACING['xl'], pady=SPACING['md'])
        
        stats = self.history_manager.get_statistics()
        stats_text = f"历史记录: {stats['total']} 条 | 成功率: {stats['success_rate']}"
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text=stats_text,
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        self.stats_label.pack()
    
    def _create_left_panel(self):
        """创建左侧面板 (历史记录)"""
        self.left_panel = ctk.CTkFrame(
            self.main_frame,
            fg_color='transparent',
            width=280,
        )
        self.left_panel.pack(side='left', fill='y', padx=(0, SPACING['md']))
        self.left_panel.pack_propagate(False)
        
        self.history_frame = HistoryFrame(
            self.left_panel,
            history_manager=self.history_manager,
        )
        self.history_frame.pack(fill='both', expand=True)
    
    def _create_center_panel(self):
        """创建中间面板 (文件列表)"""
        self.center_panel = ctk.CTkFrame(
            self.main_frame,
            fg_color='transparent',
        )
        self.center_panel.pack(side='left', fill='both', expand=True, padx=SPACING['md'])
        
        # 拖拽区域
        self.drag_drop = DragDropFrame(
            self.center_panel,
            on_click=self._select_files,
            height=150,
        )
        self.drag_drop.pack(fill='x', pady=(0, SPACING['md']))
        
        # 文件列表标题
        list_header = ctk.CTkFrame(self.center_panel, fg_color='transparent')
        list_header.pack(fill='x', pady=SPACING['xs'])
        
        list_title = ctk.CTkLabel(
            list_header,
            text='📁 待转换文件',
            font=get_font('md', bold=True),
            text_color=COLORS['text_primary'],
        )
        list_title.pack(side='left')
        
        self.file_count_label = ctk.CTkLabel(
            list_header,
            text='0 个文件',
            font=get_font('sm'),
            text_color=COLORS['text_muted'],
        )
        self.file_count_label.pack(side='right')
        
        # 文件列表
        self.file_list = FileListFrame(self.center_panel)
        self.file_list.pack(fill='both', expand=True)
    
    def _create_right_panel(self):
        """创建右侧面板 (设置)"""
        self.right_panel = ctk.CTkFrame(
            self.main_frame,
            fg_color='transparent',
            width=280,
        )
        self.right_panel.pack(side='right', fill='y', padx=(SPACING['md'], 0))
        self.right_panel.pack_propagate(False)
        
        self.settings_frame = SettingsFrame(
            self.right_panel,
            on_output_dir_change=self._on_output_dir_change,
            on_format_change=self._on_format_change,
            on_title_template_change=self._on_title_template_change,
        )
        self.settings_frame.pack(fill='x')
        
        # 支持的格式提示
        info_frame = ctk.CTkFrame(
            self.right_panel,
            fg_color=COLORS['bg_medium'],
            corner_radius=RADIUS['lg'],
        )
        info_frame.pack(fill='x', pady=(SPACING['lg'], 0))
        
        info_title = ctk.CTkLabel(
            info_frame,
            text='ℹ️ 支持的格式',
            font=get_font('md', bold=True),
            text_color=COLORS['text_primary'],
        )
        info_title.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['sm']))
        
        formats_text = """QQ音乐:
  .qmc0, .qmc3, .qmcflac
  .mflac, .mgg, .mgg1

网易云音乐:
  .ncm"""
        
        info_label = ctk.CTkLabel(
            info_frame,
            text=formats_text,
            font=get_font('xs'),
            text_color=COLORS['text_muted'],
            justify='left',
        )
        info_label.pack(anchor='w', padx=SPACING['lg'], pady=(0, SPACING['lg']))
    
    def _create_footer(self):
        """创建底部操作栏"""
        footer = ctk.CTkFrame(self, fg_color='transparent', height=100)
        footer.pack(fill='x', padx=SPACING['xl'], pady=SPACING['lg'])
        
        # 进度条
        self.progress_bar = ProgressBar(footer)
        self.progress_bar.pack(fill='x', pady=(0, SPACING['md']))
        
        # 按钮组
        btn_frame = ctk.CTkFrame(footer, fg_color='transparent')
        btn_frame.pack()
        
        # 清空按钮
        self.clear_btn = ctk.CTkButton(
            btn_frame,
            text='🗑️ 清空列表',
            width=140,
            height=45,
            fg_color=COLORS['bg_medium'],
            hover_color=COLORS['bg_hover'],
            text_color=COLORS['text_primary'],
            font=get_font('md'),
            command=self._clear_files,
        )
        self.clear_btn.pack(side='left', padx=SPACING['sm'])
        
        # 开始转换按钮
        self.convert_btn = ctk.CTkButton(
            btn_frame,
            text='🚀 开始转换',
            width=180,
            height=45,
            fg_color=COLORS['primary'],
            hover_color=COLORS['primary_hover'],
            text_color='white',
            font=get_font('md', bold=True),
            command=self._start_conversion,
        )
        self.convert_btn.pack(side='left', padx=SPACING['sm'])
        
        # 打开输出目录按钮
        self.open_dir_btn = ctk.CTkButton(
            btn_frame,
            text='📂 打开输出目录',
            width=140,
            height=45,
            fg_color=COLORS['bg_medium'],
            hover_color=COLORS['bg_hover'],
            text_color=COLORS['text_primary'],
            font=get_font('md'),
            command=self._open_output_dir,
        )
        self.open_dir_btn.pack(side='left', padx=SPACING['sm'])
    
    def _setup_drag_drop(self):
        """设置拖拽功能"""
        if not DND_AVAILABLE:
            return
        
        try:
            # 注册整个窗口为拖拽目标
            self.drop_target_register(DND_FILES)
            self.dnd_bind('<<Drop>>', self._on_drop)
            self.dnd_bind('<<DragEnter>>', lambda e: self.drag_drop.set_highlight(True))
            self.dnd_bind('<<DragLeave>>', lambda e: self.drag_drop.set_highlight(False))
        except Exception:
            # 拖拽功能不可用
            pass
    
    def _on_drop(self, event):
        """处理文件拖拽"""
        files = self._parse_drop_data(event.data)
        self._add_files(files)
        self.drag_drop.set_highlight(False)
    
    def _parse_drop_data(self, data: str) -> List[str]:
        """解析拖拽数据"""
        # Windows 格式: {path1} {path2} 或 path1\npath2
        files = []
        
        # 处理花括号包围的路径
        import re
        pattern = r'\{([^}]+)\}'
        matches = re.findall(pattern, data)
        
        if matches:
            files = matches
        else:
            # 尝试按空格分割
            files = data.split()
        
        # 过滤支持的文件
        return [f for f in files if self.converter.is_supported(f)]
    
    def _select_files(self):
        """选择文件对话框"""
        filetypes = [
            ('支持的音频文件', '*.qmc0 *.qmc3 *.qmcflac *.qmcogg *.mflac *.mflac0 *.mgg *.mgg1 *.ncm'),
            ('QQ音乐文件', '*.qmc0 *.qmc3 *.qmcflac *.qmcogg *.mflac *.mflac0 *.mgg *.mgg1'),
            ('网易云音乐文件', '*.ncm'),
            ('所有文件', '*.*'),
        ]
        
        files = filedialog.askopenfilenames(
            title='选择要转换的文件',
            filetypes=filetypes,
        )
        
        if files:
            self._add_files(list(files))
    
    def _add_files(self, files: List[str]):
        """添加文件到列表"""
        for file_path in files:
            if self.converter.is_supported(file_path):
                self.file_list.add_file(file_path)
        
        self._update_file_count()
    
    def _clear_files(self):
        """清空文件列表"""
        self.file_list.clear_all()
        self._update_file_count()
        self.progress_bar.reset()
    
    def _update_file_count(self):
        """更新文件计数"""
        count = len(self.file_list.get_files())
        self.file_count_label.configure(text=f'{count} 个文件')
    
    def _on_output_dir_change(self, directory: str):
        """输出目录改变"""
        self.output_dir = directory
    
    def _on_format_change(self, format_: str):
        """输出格式改变"""
        self.output_format = format_
    
    def _on_title_template_change(self, template: str):
        """标题模板改变"""
        self.title_template = template
        if template != 'original':
            self.title_formatter.set_template(template)
    
    def _start_conversion(self):
        """开始转换"""
        files = self.file_list.get_files()
        
        if not files:
            return
        
        if self.is_converting:
            return
        
        self.is_converting = True
        self.convert_btn.configure(state='disabled', text='⏳ 转换中...')
        
        # 在后台线程执行转换
        thread = threading.Thread(target=self._convert_files, args=(files,))
        thread.daemon = True
        thread.start()
    
    def _convert_files(self, files: List[str]):
        """转换文件（后台线程）"""
        total = len(files)
        
        for i, file_path in enumerate(files):
            # 更新状态
            self.file_list.set_file_status(file_path, 'converting')
            
            progress = i / total
            filename = Path(file_path).name
            self.after(0, lambda p=progress, f=filename: 
                self.progress_bar.set_progress(p, f'正在转换: {f}'))
            
            # 执行转换
            output_dir = self.settings_frame.get_output_dir()
            success, output_path, error = self.converter.convert_file(
                file_path,
                output_dir=output_dir,
            )
            
            # 更新状态
            status = 'success' if success else 'failed'
            self.file_list.set_file_status(file_path, status)
            
            # 记录历史
            metadata = self.converter.get_metadata(file_path)
            self.history_manager.add(
                input_path=file_path,
                output_path=output_path,
                success=success,
                error=error,
                title=metadata.get('title', ''),
                artist=metadata.get('artist', ''),
            )
        
        # 完成
        self.after(0, self._conversion_complete)
    
    def _conversion_complete(self):
        """转换完成"""
        self.is_converting = False
        self.convert_btn.configure(state='normal', text='🚀 开始转换')
        self.progress_bar.set_progress(1.0, '✓ 转换完成')
        
        # 刷新历史记录和统计
        self.history_frame.refresh()
        self._update_stats()
    
    def _update_stats(self):
        """更新统计信息"""
        stats = self.history_manager.get_statistics()
        stats_text = f"历史记录: {stats['total']} 条 | 成功率: {stats['success_rate']}"
        self.stats_label.configure(text=stats_text)
    
    def _open_output_dir(self):
        """打开输出目录"""
        output_dir = self.settings_frame.get_output_dir()
        
        if not output_dir:
            # 使用最近转换的文件目录
            files = self.file_list.get_files()
            if files:
                output_dir = str(Path(files[0]).parent)
        
        if output_dir and os.path.exists(output_dir):
            os.startfile(output_dir)


def run_app():
    """启动应用程序"""
    # 如果支持拖拽，使用 TkinterDnD 作为基础
    if DND_AVAILABLE:
        try:
            # 使用 TkinterDnD 作为底层 Tk
            root = TkinterDnD.Tk()
            root.withdraw()  # 隐藏默认窗口
            
            # 设置 CustomTkinter 主题
            ctk.set_appearance_mode('dark')
            ctk.set_default_color_theme('blue')
            
            # 创建 CTkToplevel 作为主窗口
            app = MusicConverterAppDnD(root)
            root.mainloop()
            return
        except Exception:
            pass
    
    # 否则使用普通 CTk
    app = MusicConverterApp()
    app.mainloop()


class MusicConverterAppDnD(ctk.CTkToplevel):
    """支持拖拽的音乐格式转换器主应用"""
    
    def __init__(self, master):
        super().__init__(master)
        
        # 窗口配置
        self.title('🎵 音乐格式转换器 - QQ音乐 / 网易云')
        self.geometry(f"{WINDOW['default_width']}x{WINDOW['default_height']}")
        self.minsize(WINDOW['min_width'], WINDOW['min_height'])
        self.configure(fg_color=COLORS['bg_dark'])
        
        # 关闭窗口时退出
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # 初始化组件
        self.converter = MusicConverter()
        self.history_manager = HistoryManager()
        self.title_formatter = TitleFormatter()
        
        # 状态变量
        self.output_dir: Optional[str] = None
        self.output_format: str = 'auto'
        self.title_template: str = 'artist_title'
        self.is_converting: bool = False
        
        # 创建界面
        self._create_ui()
        
        # 设置拖拽
        self._setup_drag_drop()
    
    def _on_close(self):
        self.master.destroy()
    
    def _create_ui(self):
        """创建用户界面"""
        # 顶部标题栏
        self._create_header()
        
        # 主内容区域
        self.main_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.main_frame.pack(fill='both', expand=True, padx=SPACING['xl'], pady=SPACING['lg'])
        
        # 左侧面板 (历史记录)
        self._create_left_panel()
        
        # 中间面板 (文件列表)
        self._create_center_panel()
        
        # 右侧面板 (设置)
        self._create_right_panel()
        
        # 底部操作栏
        self._create_footer()
    
    def _create_header(self):
        """创建顶部标题栏"""
        header = ctk.CTkFrame(self, fg_color=COLORS['bg_medium'], height=70)
        header.pack(fill='x', padx=SPACING['xl'], pady=(SPACING['lg'], 0))
        header.pack_propagate(False)
        
        title_frame = ctk.CTkFrame(header, fg_color='transparent')
        title_frame.pack(side='left', padx=SPACING['xl'], pady=SPACING['md'])
        
        title = ctk.CTkLabel(
            title_frame,
            text='🎵 音乐格式转换器',
            font=get_font('xl', bold=True),
            text_color=COLORS['text_primary'],
        )
        title.pack(side='left')
        
        subtitle = ctk.CTkLabel(
            title_frame,
            text='   QQ音乐 / 网易云 → MP3 / FLAC',
            font=get_font('sm'),
            text_color=COLORS['text_muted'],
        )
        subtitle.pack(side='left', padx=(SPACING['md'], 0))
        
        stats_frame = ctk.CTkFrame(header, fg_color='transparent')
        stats_frame.pack(side='right', padx=SPACING['xl'], pady=SPACING['md'])
        
        stats = self.history_manager.get_statistics()
        stats_text = f"历史记录: {stats['total']} 条 | 成功率: {stats['success_rate']}"
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text=stats_text,
            font=get_font('sm'),
            text_color=COLORS['text_secondary'],
        )
        self.stats_label.pack()
    
    def _create_left_panel(self):
        self.left_panel = ctk.CTkFrame(self.main_frame, fg_color='transparent', width=280)
        self.left_panel.pack(side='left', fill='y', padx=(0, SPACING['md']))
        self.left_panel.pack_propagate(False)
        
        self.history_frame = HistoryFrame(self.left_panel, history_manager=self.history_manager)
        self.history_frame.pack(fill='both', expand=True)
    
    def _create_center_panel(self):
        self.center_panel = ctk.CTkFrame(self.main_frame, fg_color='transparent')
        self.center_panel.pack(side='left', fill='both', expand=True, padx=SPACING['md'])
        
        self.drag_drop = DragDropFrame(self.center_panel, on_click=self._select_files, height=150)
        self.drag_drop.pack(fill='x', pady=(0, SPACING['md']))
        
        list_header = ctk.CTkFrame(self.center_panel, fg_color='transparent')
        list_header.pack(fill='x', pady=SPACING['xs'])
        
        list_title = ctk.CTkLabel(list_header, text='📁 待转换文件', font=get_font('md', bold=True), text_color=COLORS['text_primary'])
        list_title.pack(side='left')
        
        self.file_count_label = ctk.CTkLabel(list_header, text='0 个文件', font=get_font('sm'), text_color=COLORS['text_muted'])
        self.file_count_label.pack(side='right')
        
        self.file_list = FileListFrame(self.center_panel)
        self.file_list.pack(fill='both', expand=True)
    
    def _create_right_panel(self):
        self.right_panel = ctk.CTkFrame(self.main_frame, fg_color='transparent', width=280)
        self.right_panel.pack(side='right', fill='y', padx=(SPACING['md'], 0))
        self.right_panel.pack_propagate(False)
        
        self.settings_frame = SettingsFrame(
            self.right_panel,
            on_output_dir_change=self._on_output_dir_change,
            on_format_change=self._on_format_change,
            on_title_template_change=self._on_title_template_change,
        )
        self.settings_frame.pack(fill='x')
        
        info_frame = ctk.CTkFrame(self.right_panel, fg_color=COLORS['bg_medium'], corner_radius=RADIUS['lg'])
        info_frame.pack(fill='x', pady=(SPACING['lg'], 0))
        
        info_title = ctk.CTkLabel(info_frame, text='ℹ️ 支持的格式', font=get_font('md', bold=True), text_color=COLORS['text_primary'])
        info_title.pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['sm']))
        
        formats_text = "QQ音乐: .qmc0, .qmc3, .qmcflac, .mflac, .mgg\n网易云: .ncm"
        info_label = ctk.CTkLabel(info_frame, text=formats_text, font=get_font('xs'), text_color=COLORS['text_muted'], justify='left')
        info_label.pack(anchor='w', padx=SPACING['lg'], pady=(0, SPACING['lg']))
    
    def _create_footer(self):
        footer = ctk.CTkFrame(self, fg_color='transparent', height=100)
        footer.pack(fill='x', padx=SPACING['xl'], pady=SPACING['lg'])
        
        self.progress_bar = ProgressBar(footer)
        self.progress_bar.pack(fill='x', pady=(0, SPACING['md']))
        
        btn_frame = ctk.CTkFrame(footer, fg_color='transparent')
        btn_frame.pack()
        
        self.clear_btn = ctk.CTkButton(btn_frame, text='🗑️ 清空列表', width=140, height=45, fg_color=COLORS['bg_medium'], hover_color=COLORS['bg_hover'], text_color=COLORS['text_primary'], font=get_font('md'), command=self._clear_files)
        self.clear_btn.pack(side='left', padx=SPACING['sm'])
        
        self.convert_btn = ctk.CTkButton(btn_frame, text='🚀 开始转换', width=180, height=45, fg_color=COLORS['primary'], hover_color=COLORS['primary_hover'], text_color='white', font=get_font('md', bold=True), command=self._start_conversion)
        self.convert_btn.pack(side='left', padx=SPACING['sm'])
        
        self.open_dir_btn = ctk.CTkButton(btn_frame, text='📂 打开输出目录', width=140, height=45, fg_color=COLORS['bg_medium'], hover_color=COLORS['bg_hover'], text_color=COLORS['text_primary'], font=get_font('md'), command=self._open_output_dir)
        self.open_dir_btn.pack(side='left', padx=SPACING['sm'])
    
    def _setup_drag_drop(self):
        if DND_AVAILABLE:
            try:
                self.drop_target_register(DND_FILES)
                self.dnd_bind('<<Drop>>', self._on_drop)
                self.dnd_bind('<<DragEnter>>', lambda e: self.drag_drop.set_highlight(True))
                self.dnd_bind('<<DragLeave>>', lambda e: self.drag_drop.set_highlight(False))
            except Exception:
                pass
    
    def _on_drop(self, event):
        files = self._parse_drop_data(event.data)
        self._add_files(files)
        self.drag_drop.set_highlight(False)
    
    def _parse_drop_data(self, data: str) -> List[str]:
        import re
        files = []
        pattern = r'\{([^}]+)\}'
        matches = re.findall(pattern, data)
        if matches:
            files = matches
        else:
            files = data.split()
        return [f for f in files if self.converter.is_supported(f)]
    
    def _select_files(self):
        filetypes = [
            ('支持的音频文件', '*.qmc0 *.qmc3 *.qmcflac *.qmcogg *.mflac *.mflac0 *.mgg *.mgg1 *.ncm'),
            ('所有文件', '*.*'),
        ]
        files = filedialog.askopenfilenames(title='选择要转换的文件', filetypes=filetypes)
        if files:
            self._add_files(list(files))
    
    def _add_files(self, files: List[str]):
        for file_path in files:
            if self.converter.is_supported(file_path):
                self.file_list.add_file(file_path)
        self._update_file_count()
    
    def _clear_files(self):
        self.file_list.clear_all()
        self._update_file_count()
        self.progress_bar.reset()
    
    def _update_file_count(self):
        count = len(self.file_list.get_files())
        self.file_count_label.configure(text=f'{count} 个文件')
    
    def _on_output_dir_change(self, directory: str):
        self.output_dir = directory
    
    def _on_format_change(self, format_: str):
        self.output_format = format_
    
    def _on_title_template_change(self, template: str):
        self.title_template = template
        if template != 'original':
            self.title_formatter.set_template(template)
    
    def _start_conversion(self):
        files = self.file_list.get_files()
        if not files or self.is_converting:
            return
        
        self.is_converting = True
        self.convert_btn.configure(state='disabled', text='⏳ 转换中...')
        
        thread = threading.Thread(target=self._convert_files, args=(files,))
        thread.daemon = True
        thread.start()
    
    def _convert_files(self, files: List[str]):
        total = len(files)
        for i, file_path in enumerate(files):
            self.file_list.set_file_status(file_path, 'converting')
            progress = i / total
            filename = Path(file_path).name
            self.after(0, lambda p=progress, f=filename: self.progress_bar.set_progress(p, f'正在转换: {f}'))
            
            output_dir = self.settings_frame.get_output_dir()
            success, output_path, error = self.converter.convert_file(file_path, output_dir=output_dir)
            
            status = 'success' if success else 'failed'
            self.file_list.set_file_status(file_path, status)
            
            metadata = self.converter.get_metadata(file_path)
            self.history_manager.add(input_path=file_path, output_path=output_path, success=success, error=error, title=metadata.get('title', ''), artist=metadata.get('artist', ''))
        
        self.after(0, self._conversion_complete)
    
    def _conversion_complete(self):
        self.is_converting = False
        self.convert_btn.configure(state='normal', text='🚀 开始转换')
        self.progress_bar.set_progress(1.0, '✓ 转换完成')
        self.history_frame.refresh()
        self._update_stats()
    
    def _update_stats(self):
        stats = self.history_manager.get_statistics()
        stats_text = f"历史记录: {stats['total']} 条 | 成功率: {stats['success_rate']}"
        self.stats_label.configure(text=stats_text)
    
    def _open_output_dir(self):
        output_dir = self.settings_frame.get_output_dir()
        if not output_dir:
            files = self.file_list.get_files()
            if files:
                output_dir = str(Path(files[0]).parent)
        if output_dir and os.path.exists(output_dir):
            os.startfile(output_dir)


if __name__ == '__main__':
    run_app()
