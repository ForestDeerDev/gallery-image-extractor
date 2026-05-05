"""
通用摄影网站图片爬虫

一个用于抓取摄影网站图片的 Python 爬虫工具。
支持多站点配置，可通过配置文件自定义目标网站。
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .scraper import PhotoExtractor
from .gallery_crawler import GalleryCrawler

__all__ = ["PhotoExtractor", "GalleryCrawler"]
