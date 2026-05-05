"""
通用图片提取器

用于从摄影网站提取和下载高质量图片的主要模块。
支持多站点配置，可通过配置文件自定义目标网站。
"""

import logging
import os
import re
import sys
from pathlib import Path
from typing import List, Optional, Set
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# 处理相对导入问题
try:
    from .config import get_config
except ImportError:
    # 如果作为独立脚本运行，添加父目录到路径
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from src.config import get_config


class PhotoExtractor:
    """
    通用摄影网站图片提取器
    
    主要功能：
    - 从图集页面提取高质量图片链接
    - 下载图片到本地文件夹
    - 自动恢复 WordPress 压缩的原图
    - 智能过滤无效图片
    - 支持多站点配置
    """
    
    def __init__(self, log_level: str = "INFO", config_file: Optional[str] = None):
        """
        初始化提取器
        
        Args:
            log_level: 日志级别
            config_file: 配置文件路径（可选）
        """
        self.config = get_config(config_file)
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.config.USER_AGENT})
        
        # 设置日志
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        self.logger = logging.getLogger(__name__)
        
        # 图片URL正则表达式
        self.img_re = re.compile(
            r'https?://[^\s"\']+\.(?:jpg|jpeg|png|webp)',
            re.IGNORECASE
        )
    
    def force_original(self, url: str) -> str:
        """
        恢复 WordPress 压缩的原图URL
        
        WordPress 通常会创建多种尺寸的图片，URL格式如：
        image-150x150.jpg, image-300x200.jpg 等
        此方法会移除尺寸部分，获取原图URL
        
        Args:
            url: 可能包含尺寸信息的图片URL
            
        Returns:
            原图URL
        """
        # 移除查询参数
        url = url.split("?")[0]
        
        # 移除尺寸信息，如 -150x150, -300x200 等
        return re.sub(
            r"-\d+x\d+(?=\.(jpg|jpeg|png|webp)$)",
            "",
            url,
            flags=re.IGNORECASE
        )
    
    def is_valid_gallery_url(self, url: str) -> bool:
        """
        检查URL是否为有效的图集页面
        
        Args:
            url: 要检查的URL
            
        Returns:
            是否为有效的图集页面URL
        """
        parsed = urlparse(url)
        path = parsed.path.strip("/")
        
        # 排除网站首页
        if path == "" or path == "proj":
            return False
        
        # 排除分类页面
        excluded_paths = [
            "bio", "gallery", "centerfolds", "covers", "exhibitions",
            "model-data-sheet", "proj-cat", "contact", "about"
        ]
        
        path_parts = path.split("/")
        for part in path_parts:
            if part in excluded_paths:
                return False
        
        # 必须包含具体的图集名称（最后一个路径部分不能为空）
        last_part = path_parts[-1] if path_parts else ""
        if not last_part or last_part in excluded_paths:
            return False
            
        return True
    
    def get_gallery_name(self, gallery_url: str) -> str:
        """
        从图集URL提取图集名称，用于创建文件夹
        
        Args:
            gallery_url: 图集页面URL
            
        Returns:
            清理后的图集名称
        """
        path = urlparse(gallery_url).path.strip("/")
        name = path.split("/")[-1]
        
        # 清理文件系统非法字符
        name = re.sub(r'[<>:"/\\|?*]', '_', name)
        
        return name or "gallery"
    
    def is_valid_image(self, url: str) -> bool:
        """
        检查图片URL是否有效且符合要求
        
        Args:
            url: 图片URL
            
        Returns:
            是否为有效的目标图片
        """
        # 必须是上传目录的图片
        if "/wp-content/uploads/" not in url:
            return False
        
        # 检查是否包含排除关键词
        url_lower = url.lower()
        for keyword in self.config.INVALID_IMAGE_KEYWORDS:
            if keyword in url_lower:
                return False
        
        # 检查文件扩展名
        parsed = urlparse(url)
        ext = Path(parsed.path).suffix.lower()
        return ext in self.config.SUPPORTED_IMAGE_EXTENSIONS
    
    def parse_srcset(self, srcset: str) -> Optional[str]:
        """
        解析 srcset 属性，获取最大尺寸的图片URL
        
        Args:
            srcset: HTML img 标签的 srcset 属性值
            
        Returns:
            最大尺寸图片的URL，如果没有则返回None
        """
        if not srcset:
            return None
        
        best_url = None
        best_size = -1
        
        for item in srcset.split(","):
            parts = item.strip().split()
            
            if len(parts) >= 2:
                url = parts[0]
                size_part = parts[1]
                
                try:
                    if size_part.endswith("w"):
                        size = int(size_part[:-1])
                    else:
                        size = 0
                    
                    if size > best_size:
                        best_size = size
                        best_url = url
                except ValueError:
                    continue
        
        return best_url
    
    def extract_images(self, gallery_url: str) -> List[str]:
        """
        从图集页面提取所有有效图片URL
        
        Args:
            gallery_url: 图集页面URL
            
        Returns:
            排序后的图片URL列表
            
        Raises:
            requests.RequestException: 网络请求失败
        """
        self.logger.info(f"开始提取图集图片: {gallery_url}")
        
        try:
            response = self.session.get(gallery_url, timeout=self.config.REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as e:
            self.logger.error(f"请求图集页面失败: {e}")
            raise
        
        soup = BeautifulSoup(response.text, "html.parser")
        images: Set[str] = set()
        
        # 从 meta 标签提取图片
        for meta in soup.find_all("meta"):
            prop = meta.get("property") or meta.get("name")
            
            if prop in ["og:image", "twitter:image"]:
                content = meta.get("content")
                if content:
                    full_url = urljoin(gallery_url, content)
                    if self.is_valid_image(full_url):
                        images.add(self.force_original(full_url))
        
        # 从 img 标签提取图片
        for img in soup.find_all("img"):
            # 优先使用 srcset
            srcset = img.get("srcset")
            if srcset:
                best_url = self.parse_srcset(srcset)
                if best_url:
                    full_url = urljoin(gallery_url, best_url)
                    if self.is_valid_image(full_url):
                        images.add(self.force_original(full_url))
            
            # 备用方案：检查其他属性
            for attr in ["src", "data-src", "data-lazy-src"]:
                val = img.get(attr)
                if val:
                    full_url = urljoin(gallery_url, val)
                    if self.is_valid_image(full_url):
                        images.add(self.force_original(full_url))
        
        result = sorted(images)
        self.logger.info(f"提取到 {len(result)} 张图片")
        return result
    
    def download_gallery(
        self, 
        gallery_url: str, 
        base_folder: Optional[str] = None
    ) -> Path:
        """
        下载整个图集的图片
        
        Args:
            gallery_url: 图集页面URL
            base_folder: 下载的基础文件夹名称（可选，默认使用配置文件中的设置）
            
        Returns:
            图集下载目录的路径
        """
        if base_folder is None:
            base_folder = self.config.DEFAULT_DOWNLOAD_FOLDER
        images = self.extract_images(gallery_url)
        
        gallery_name = self.get_gallery_name(gallery_url)
        
        # 直接使用图集名称作为文件夹，创建在downloads目录下
        if base_folder and base_folder != self.config.DEFAULT_DOWNLOAD_FOLDER:
            # 如果指定了特殊的base_folder，则使用它
            gallery_folder = self.config.DOWNLOADS_DIR / base_folder / gallery_name
        else:
            # 默认情况下，直接在downloads目录下创建图集文件夹
            gallery_folder = self.config.DOWNLOADS_DIR / gallery_name
        
        # 创建下载目录
        gallery_folder.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"图集保存到: {gallery_folder}")
        self.logger.info(f"发现图片: {len(images)} 张")
        
        success_count = 0
        for idx, img_url in enumerate(images, start=1):
            ext = Path(urlparse(img_url).path).suffix
            filename = f"{gallery_name}_{idx:03d}{ext}"
            filepath = gallery_folder / filename
            
            # 跳过已存在的文件
            if filepath.exists():
                self.logger.info(f"[{idx}/{len(images)}] 跳过已存在: {filename}")
                success_count += 1
                continue
            
            try:
                response = self.session.get(img_url, timeout=self.config.DOWNLOAD_TIMEOUT)
                response.raise_for_status()
                
                with open(filepath, "wb") as f:
                    f.write(response.content)
                
                self.logger.info(f"[{idx}/{len(images)}] 下载完成: {filename}")
                success_count += 1
                
            except Exception as e:
                self.logger.error(f"下载失败: {img_url} -> {e}")
        
        self.logger.info(f"下载完成: {success_count}/{len(images)} 张图片")
        return gallery_folder


# 使用示例
if __name__ == "__main__":
    extractor = PhotoExtractor()
    
    # 示例URL（请根据配置文件中的站点修改）
    url = "https://example-photography.com/"
    
    # 下载图集
    extractor.download_gallery(url)

