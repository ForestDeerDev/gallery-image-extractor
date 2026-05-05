"""
配置管理模块
支持从YAML配置文件动态加载配置，实现多站点支持
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class Config:
    """配置管理类，支持从YAML文件加载配置"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        初始化配置
        
        Args:
            config_file: 配置文件路径，默认使用项目根目录下的config.yaml
        """
        self.project_root = Path(__file__).parent.parent
        
        if config_file is None:
            config_file = self.project_root / "config.yaml"
        else:
            config_file = Path(config_file)
        
        self.config_file = config_file
        self._config = self._load_config()
        self._setup_paths()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except FileNotFoundError:
            raise FileNotFoundError(f"配置文件不存在: {self.config_file}")
        except yaml.YAMLError as e:
            raise ValueError(f"配置文件格式错误: {e}")
    
    def _setup_paths(self):
        """设置路径相关配置"""
        # 基础路径
        self.PROJECT_ROOT = self.project_root
        
        # 获取当前站点配置
        current_site = self.get_current_site_config()
        
        # 站点特定配置
        self.BASE_URL = current_site['base_url']
        self.PHOTOGRAPHER = current_site['photographer']
        self.DEFAULT_DOWNLOAD_FOLDER = current_site['download_folder']
        
        # 文件路径配置
        paths_config = self._config.get('paths', {})
        
        if paths_config.get('data_dir'):
            self.DATA_DIR = Path(paths_config['data_dir'])
        else:
            self.DATA_DIR = self.PROJECT_ROOT / "data"
            
        if paths_config.get('downloads_dir'):
            self.DOWNLOADS_DIR = Path(paths_config['downloads_dir'])
        else:
            self.DOWNLOADS_DIR = self.PROJECT_ROOT / "downloads"
        
        self.GALLERY_LINKS_FILE = self.DATA_DIR / "gallery_links.txt"
        self.IMAGE_LINKS_FILE = self.DATA_DIR / "image_links.txt"
        
        # 全局配置
        global_config = self._config.get('global', {})
        
        # 爬虫配置
        self.MAX_SCROLL_ROUNDS = global_config.get('max_scroll_rounds', 15)
        self.REQUEST_TIMEOUT = global_config.get('request_timeout', 30)
        self.DOWNLOAD_TIMEOUT = global_config.get('download_timeout', 60)
        self.SCROLL_DELAY = global_config.get('scroll_delay', 2)
        self.LOAD_MORE_DELAY = global_config.get('load_more_delay', 3)
        
        # 请求头配置
        self.USER_AGENT = global_config.get(
            'user_agent', 
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        
        # 图片过滤配置
        self.INVALID_IMAGE_KEYWORDS = global_config.get(
            'invalid_image_keywords',
            ["logo", "icon", "avatar", "thumb", "thumbnail", "crop"]
        )
        
        # 排除的链接关键词
        self.EXCLUDED_LINK_KEYWORDS = global_config.get(
            'excluded_link_keywords',
            ["#", "javascript:", "facebook", "instagram", "twitter", ".mp4", ".mov", ".webm", "video", "mailto:"]
        )
        
        # 支持的图片格式
        self.SUPPORTED_IMAGE_EXTENSIONS = global_config.get(
            'supported_image_extensions',
            [".jpg", ".jpeg", ".png", ".webp"]
        )
        
        # 下载配置
        self.MAX_FILENAME_LENGTH = global_config.get('max_filename_length', 255)
        
        # 日志配置
        self.LOG_LEVEL = global_config.get('log_level', 'INFO')
        self.LOG_FORMAT = global_config.get(
            'log_format',
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
    
    def get_current_site_config(self) -> Dict[str, Any]:
        """获取当前站点配置"""
        current_site_name = self._config.get('current_site')
        sites = self._config.get('sites', [])
        
        # 如果没有指定当前站点，使用第一个站点
        if not current_site_name and sites:
            current_site_name = sites[0]['name']
            self._config['current_site'] = current_site_name
        
        for site in sites:
            if site['name'] == current_site_name:
                return site
        
        raise ValueError(f"未找到站点配置: {current_site_name}，请检查配置文件中的sites设置")
    
    def get_all_sites(self) -> list:
        """获取所有站点配置"""
        return self._config.get('sites', [])
    
    def switch_site(self, site_name: str):
        """切换当前站点"""
        sites = self._config.get('sites', [])
        site_names = [site['name'] for site in sites]
        
        if site_name not in site_names:
            raise ValueError(f"站点不存在: {site_name}，可用站点: {site_names}")
        
        self._config['current_site'] = site_name
        self._setup_paths()
    
    def save_config(self):
        """保存配置到文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)

# 全局配置实例
_config_instance = None

def get_config(config_file: Optional[str] = None) -> Config:
    """获取配置实例（单例模式）"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_file)
    return _config_instance

# 为了向后兼容，提供直接访问配置的属性
config = get_config()

# 向后兼容的常量定义
BASE_URL = config.BASE_URL
PROJECT_ROOT = config.PROJECT_ROOT
DATA_DIR = config.DATA_DIR
DOWNLOADS_DIR = config.DOWNLOADS_DIR
GALLERY_LINKS_FILE = config.GALLERY_LINKS_FILE
IMAGE_LINKS_FILE = config.IMAGE_LINKS_FILE
MAX_SCROLL_ROUNDS = config.MAX_SCROLL_ROUNDS
REQUEST_TIMEOUT = config.REQUEST_TIMEOUT
DOWNLOAD_TIMEOUT = config.DOWNLOAD_TIMEOUT
SCROLL_DELAY = config.SCROLL_DELAY
LOAD_MORE_DELAY = config.LOAD_MORE_DELAY
USER_AGENT = config.USER_AGENT
INVALID_IMAGE_KEYWORDS = config.INVALID_IMAGE_KEYWORDS
EXCLUDED_LINK_KEYWORDS = config.EXCLUDED_LINK_KEYWORDS
SUPPORTED_IMAGE_EXTENSIONS = config.SUPPORTED_IMAGE_EXTENSIONS
DEFAULT_DOWNLOAD_FOLDER = config.DEFAULT_DOWNLOAD_FOLDER
MAX_FILENAME_LENGTH = config.MAX_FILENAME_LENGTH
LOG_LEVEL = config.LOG_LEVEL
LOG_FORMAT = config.LOG_FORMAT
PHOTOGRAPHER = config.PHOTOGRAPHER

def ensure_directories():
    """确保所有必要的目录存在"""
    config = get_config()
    config.DATA_DIR.mkdir(exist_ok=True)
    config.DOWNLOADS_DIR.mkdir(exist_ok=True)
