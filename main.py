#!/usr/bin/env python3
"""
Ana Dias Photography Scraper - 主入口脚本

使用方法:
    python main.py --crawl          # 爬取图集链接
    python main.py --download       # 下载所有图集
    python main.py --gallery URL    # 下载指定图集
    python main.py --help           # 显示帮助
"""

import argparse
import sys
from pathlib import Path

from src.scraper import PhotoExtractor
from src.gallery_crawler import GalleryCrawler
from src.config import GALLERY_LINKS_FILE, ensure_directories, get_config


def crawl_galleries(args):
    """爬取图集链接"""
    print("🕷️  开始爬取图集链接...")
    
    crawler = GalleryCrawler()
    links = crawler.run(headless=args.headless, append=args.append)
    
    print(f"✅ 完成！共发现 {len(links)} 个图集链接")
    print(f"📁 链接已保存到: {GALLERY_LINKS_FILE}")


def download_gallery(args):
    """下载指定图集"""
    print(f"📸 开始下载图集: {args.url}")
    
    config = get_config()
    extractor = PhotoExtractor(log_level=args.log_level)
    folder = extractor.download_gallery(args.url, args.folder if hasattr(args, 'folder') and args.folder else None)
    
    print(f"✅ 下载完成！图片保存到: {folder}")


def download_all(args):
    """下载所有图集"""
    if not GALLERY_LINKS_FILE.exists():
        print(f"❌ 未找到图集链接文件: {GALLERY_LINKS_FILE}")
        print("请先运行 'python main.py --crawl' 获取图集链接")
        sys.exit(1)
    
    print("📸 开始批量下载图集...")
    
    # 读取图集链接
    with open(GALLERY_LINKS_FILE, "r", encoding="utf-8") as f:
        gallery_urls = [line.strip() for line in f if line.strip()]
    
    print(f"📋 共找到 {len(gallery_urls)} 个链接")
    
    # 过滤无效的图集URL
    extractor = PhotoExtractor(log_level=args.log_level)
    valid_urls = []
    for url in gallery_urls:
        if extractor.is_valid_gallery_url(url):
            valid_urls.append(url)
        else:
            print(f"⚠️  跳过无效链接: {url}")
    
    print(f"✅ 有效图集: {len(valid_urls)} 个")
    
    for i, url in enumerate(valid_urls, 1):
        print(f"\n[{i}/{len(valid_urls)}] 处理图集: {url}")
        
        try:
            extractor.download_gallery(url)
        except KeyboardInterrupt:
            print("\n⚠️  用户中断下载")
            break
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            continue
    
    print("\n✅ 批量下载完成！")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="通用摄影网站爬虫 - 支持多站点配置的图片爬虫",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s crawl                    # 爬取图集链接
  %(prog)s download --url "URL"     # 下载指定图集
  %(prog)s download-all             # 下载所有图集
  %(prog)s crawl --headless         # 无头模式爬取
  %(prog)s --config custom.yaml     # 使用自定义配置文件
        """
    )
    
    # 全局参数
    parser.add_argument("--config", help="自定义配置文件路径")
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # 爬取命令
    crawl_parser = subparsers.add_parser("crawl", help="爬取图集链接")
    crawl_parser.add_argument("--headless", action="store_true", help="无头模式运行")
    crawl_parser.add_argument("--append", action="store_true", default=True, help="追加到现有链接")
    
    # 下载命令
    download_parser = subparsers.add_parser("download", help="下载指定图集")
    download_parser.add_argument("--url", required=True, help="图集URL")
    download_parser.add_argument("--folder", default="anadias_galleries", help="下载文件夹名称")
    download_parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"], help="日志级别")
    
    # 批量下载命令
    download_all_parser = subparsers.add_parser("download-all", help="下载所有图集")
    download_all_parser.add_argument("--folder", default="anadias_galleries", help="下载文件夹名称")
    download_all_parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"], help="日志级别")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 确保目录存在
    ensure_directories()
    
    try:
        # 加载配置
        config = get_config(args.config if hasattr(args, 'config') and args.config else None)
        
        if args.command == "crawl":
            crawl_galleries(args)
        elif args.command == "download":
            download_gallery(args)
        elif args.command == "download-all":
            download_all(args)
    except KeyboardInterrupt:
        print("\n⚠️  用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
