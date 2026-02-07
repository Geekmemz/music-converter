"""
主题配置
"""

# 颜色主题
COLORS = {
    # 主色调
    'primary': '#6366F1',       # 靛蓝色 - 主要按钮、强调色
    'primary_hover': '#4F46E5',
    'primary_dark': '#4338CA',
    
    # 次要色调
    'secondary': '#8B5CF6',     # 紫色 - 次要元素
    'secondary_hover': '#7C3AED',
    
    # 成功、警告、错误
    'success': '#10B981',       # 绿色
    'success_bg': '#064E3B',
    'warning': '#F59E0B',       # 橙色
    'warning_bg': '#78350F',
    'error': '#EF4444',         # 红色
    'error_bg': '#7F1D1D',
    
    # 背景色
    'bg_dark': '#0F172A',       # 最深背景
    'bg_medium': '#1E293B',     # 中等背景
    'bg_light': '#334155',      # 浅背景
    'bg_hover': '#475569',      # 悬停背景
    
    # 文本色
    'text_primary': '#F8FAFC',  # 主要文本
    'text_secondary': '#94A3B8', # 次要文本
    'text_muted': '#64748B',    # 弱化文本
    
    # 边框色
    'border': '#475569',
    'border_light': '#334155',
    
    # 渐变色
    'gradient_start': '#6366F1',
    'gradient_end': '#8B5CF6',
}

# 字体配置
FONTS = {
    'family': ('Microsoft YaHei UI', 'Segoe UI', 'sans-serif'),
    'size_xs': 10,
    'size_sm': 11,
    'size_md': 13,
    'size_lg': 15,
    'size_xl': 18,
    'size_2xl': 24,
    'size_3xl': 32,
}

# 间距配置
SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 12,
    'lg': 16,
    'xl': 24,
    '2xl': 32,
    '3xl': 48,
}

# 圆角配置
RADIUS = {
    'sm': 4,
    'md': 8,
    'lg': 12,
    'xl': 16,
    'full': 9999,
}

# 阴影配置 (暂时不使用，tkinter 不直接支持)
SHADOWS = {
    'sm': '0 1px 2px rgba(0, 0, 0, 0.3)',
    'md': '0 4px 6px rgba(0, 0, 0, 0.4)',
    'lg': '0 10px 15px rgba(0, 0, 0, 0.5)',
}

# 动画配置
ANIMATION = {
    'duration_fast': 150,
    'duration_normal': 250,
    'duration_slow': 400,
}

# 窗口配置
WINDOW = {
    'min_width': 1000,
    'min_height': 700,
    'default_width': 1200,
    'default_height': 800,
}


def get_font(size: str = 'md', bold: bool = False) -> tuple:
    """
    获取字体配置
    
    Args:
        size: 字体大小 (xs, sm, md, lg, xl, 2xl, 3xl)
        bold: 是否加粗
        
    Returns:
        字体配置元组
    """
    font_size = FONTS.get(f'size_{size}', FONTS['size_md'])
    weight = 'bold' if bold else 'normal'
    return (FONTS['family'][0], font_size, weight)


def hex_to_rgb(hex_color: str) -> tuple:
    """
    将十六进制颜色转换为 RGB
    
    Args:
        hex_color: 十六进制颜色字符串
        
    Returns:
        RGB 元组
    """
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb: tuple) -> str:
    """
    将 RGB 转换为十六进制颜色
    
    Args:
        rgb: RGB 元组
        
    Returns:
        十六进制颜色字符串
    """
    return '#%02x%02x%02x' % rgb


def blend_colors(color1: str, color2: str, ratio: float = 0.5) -> str:
    """
    混合两种颜色
    
    Args:
        color1: 第一种颜色
        color2: 第二种颜色
        ratio: 混合比例 (0-1, 0=全color1, 1=全color2)
        
    Returns:
        混合后的颜色
    """
    rgb1 = hex_to_rgb(color1)
    rgb2 = hex_to_rgb(color2)
    
    blended = tuple(
        int(rgb1[i] * (1 - ratio) + rgb2[i] * ratio)
        for i in range(3)
    )
    
    return rgb_to_hex(blended)
