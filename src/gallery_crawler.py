"""
通用图集爬虫

用于抓取摄影网站所有图集链接的模块。
支持多站点配置，可通过配置文件自定义目标网站。
"""

import logging
import sys
import time
from pathlib import Path
from typing import Set, Optional
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

# 处理相对导入问题
try:
    from .config import get_config
except ImportError:
    # 如果作为独立脚本运行，添加父目录到路径
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from src.config import get_config


class GalleryCrawler:
    """
    通用摄影网站图集链接爬虫
    
    主要功能：
    - 自动滚动页面加载更多内容
    - 提取所有有效的图集链接
    - 保存链接到文件
    - 支持断点续传
    - 支持多站点配置
    """
    
    def __init__(self, log_level: str = "INFO", config_file: Optional[str] = None):
        """
        初始化爬虫
        
        Args:
            log_level: 日志级别
            config_file: 配置文件路径（可选）
        """
        self.config = get_config(config_file)
        
        # 设置日志
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        self.logger = logging.getLogger(__name__)
        
        # 确保数据目录存在
        self.config.DATA_DIR.mkdir(exist_ok=True)
    
    def extract_links(self, page) -> Set[str]:
        """
        从页面提取所有有效链接
        
        Args:
            page: Playwright 页面对象
            
        Returns:
            有效链接的集合
        """
        links = set()
        
        try:
            # 获取所有链接元素
            for a in page.locator("a").all():
                try:
                    href = a.get_attribute("href")
                    if not href:
                        continue
                    
                    # 转换为完整URL
                    full_url = urljoin(self.config.BASE_URL, href)
                    
                    # 仅保留本站链接
                    if self.config.BASE_URL not in full_url:
                        continue
                    
                    # 排除无效链接
                    if any(
                        bad in full_url.lower()
                        for bad in self.config.EXCLUDED_LINK_KEYWORDS
                    ):
                        continue
                    
                    links.add(full_url)
                    
                except Exception as e:
                    self.logger.debug(f"提取链接时出错: {e}")
                    continue
        
        except Exception as e:
            self.logger.error(f"提取页面链接失败: {e}")
        
        return links
    
    def crawl_galleries(self, headless: bool = False) -> Set[str]:
        """
        爬取所有图集链接
        
        Args:
            headless: 是否无头模式运行浏览器
            
        Returns:
            所有图集链接的集合
        """
        self.logger.info("开始爬取图集链接...")
        
        all_links = set()
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                browser = p.firefox.launch(headless=headless)
                page = browser.new_page()
                
                # 设置用户代理
                page.set_extra_http_headers({"User-Agent": self.config.USER_AGENT})
                
                self.logger.info("打开主页...")
                page.goto(self.config.BASE_URL, timeout=60000)
                
                # 滚动加载内容
                for round_num in range(self.config.MAX_SCROLL_ROUNDS):
                    self.logger.info(f"===== 滚动轮次 {round_num + 1}/{self.config.MAX_SCROLL_ROUNDS} =====")
                    
                    # 滚动到底部
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(self.config.SCROLL_DELAY)
                    
                    # 智能按钮处理逻辑
                    try:
                        max_wait_time = 30  # 最大等待30秒
                        wait_interval = 1   # 每秒检查一次
                        waited_time = 0
                        
                        while waited_time < max_wait_time:
                            # 检查页面上的按钮状态
                            load_more_btn = page.locator("text=LOAD MORE")
                            loading_btn = page.locator("text=LOADING")
                            
                            load_more_count = load_more_btn.count()
                            loading_count = loading_btn.count()
                            
                            self.logger.info(f"按钮状态 - LOAD MORE: {load_more_count}, LOADING: {loading_count}")
                            
                            if loading_count > 0:
                                # 正在加载中，等待
                                self.logger.info("内容正在加载中，等待...")
                                time.sleep(wait_interval)
                                waited_time += wait_interval
                                continue
                            elif load_more_count > 0:
                                # 有LOAD MORE按钮，点击它
                                try:
                                    button_text = load_more_btn.first.inner_text()
                                    self.logger.info(f"找到按钮: '{button_text}'，准备点击")
                                    
                                    load_more_btn.first.click()
                                    self.logger.info("已点击 LOAD MORE 按钮")
                                    
                                    # 点击后等待内容加载
                                    time.sleep(self.config.LOAD_MORE_DELAY)
                                    break
                                except Exception as click_e:
                                    self.logger.error(f"点击按钮失败: {click_e}")
                                    break
                            else:
                                # 既没有LOAD MORE也没有LOADING，说明加载完成
                                self.logger.info("没有找到LOAD MORE或LOADING按钮，可能已加载完所有内容")
                                break
                        
                        # 如果等待超时，记录日志
                        if waited_time >= max_wait_time:
                            self.logger.warning("等待按钮状态超时")
                            
                    except Exception as e:
                        self.logger.error(f"按钮处理过程出错: {e}")
                    
                    # 提取当前页面的链接
                    current_links = self.extract_links(page)
                    new_links = current_links - all_links
                    
                    self.logger.info(f"发现新链接: {len(new_links)} 个")
                    
                    # 如果连续3轮没有新链接，才认为已经加载完所有内容
                    if not new_links:
                        self.no_new_links_count = getattr(self, 'no_new_links_count', 0) + 1
                        self.logger.info(f"第{self.no_new_links_count}次没有发现新链接")
                        if self.no_new_links_count >= 3:
                            self.logger.info("连续3次没有发现新链接，可能已加载完所有内容")
                            break
                    else:
                        self.no_new_links_count = 0  # 重置计数器
                    
                    all_links.update(new_links)
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f"爬取过程中出错: {e}")
            raise
        
        self.logger.info(f"总共发现 {len(all_links)} 个链接")
        return all_links
    
    def save_links(self, links: Set[str]) -> None:
        """
        保存链接到文件
        
        Args:
            links: 要保存的链接集合
        """
        try:
            with open(self.config.GALLERY_LINKS_FILE, "w", encoding="utf-8") as f:
                for link in sorted(links):
                    f.write(link + "\n")
            
            self.logger.info(f"链接已保存到: {self.config.GALLERY_LINKS_FILE}")
            
        except Exception as e:
            self.logger.error(f"保存链接失败: {e}")
            raise
    
    def load_existing_links(self) -> Set[str]:
        """
        加载已存在的链接
        
        Returns:
            已保存链接的集合
        """
        links = set()
        
        if self.config.GALLERY_LINKS_FILE.exists():
            try:
                with open(self.config.GALLERY_LINKS_FILE, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            links.add(line)
                
                self.logger.info(f"加载了 {len(links)} 个已存在链接")
                
            except Exception as e:
                self.logger.error(f"加载已存在链接失败: {e}")
        
        return links
    
    def run(self, headless: bool = False, append: bool = False) -> Set[str]:
        """
        运行爬虫
        
        Args:
            headless: 是否无头模式
            append: 是否追加到现有链接
            
        Returns:
            所有链接的集合
        """
        # 加载已存在链接
        existing_links = self.load_existing_links() if append else set()
        
        # 爬取新链接
        new_links = self.crawl_galleries(headless=headless)
        
        # 合并链接
        all_links = existing_links.union(new_links)
        
        # 保存所有链接
        self.save_links(all_links)
        
        return all_links


def main():
    """主函数"""
    crawler = GalleryCrawler()
    
    # 运行爬虫（显示浏览器界面）
    crawler.run(headless=False, append=True)


if __name__ == "__main__":
    main()
