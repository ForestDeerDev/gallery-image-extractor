# Gallery Image Extractor

[English](README_EN.md) | 中文

一个支持多站点配置的通用摄影网站图片爬虫工具，可通过配置文件自定义目标网站。

## 功能特性

- 🕷️ 自动抓取网站图集链接
- 📸 提取高质量原图
- 📁 按图集分类下载
- 🔄 支持断点续传
- 🎯 智能过滤无效图片
- 🔧 支持多站点配置
- 📝 YAML配置文件
- 🔌 插件化架构

## 安装说明

### 1. 克隆项目
```bash
git clone https://github.com/yourusername/gallery-image-extractor.git
cd gallery-image-extractor
```

### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 安装 Playwright 浏览器
```bash
python -m playwright install firefox
```

### 5. 配置网站信息
复制示例配置文件并根据需要修改：
```bash
cp config.example.yaml config.yaml
```

编辑 `config.yaml` 文件，配置目标网站信息：
```yaml
sites:
  - name: "example_photography"
    base_url: "https://example-photography.com/"
    photographer: "Example Photographer"
    download_folder: "example_galleries"
    description: "Example Photography - 摄影作品展示"

current_site: "example_photography"
```

## 使用方法

### 命令行使用

#### 1. 获取图集链接
```bash
python main.py crawl
```
或使用无头模式：
```bash
python main.py crawl --headless
```

#### 2. 下载所有图集
```bash
python main.py download-all
```

#### 3. 下载指定图集
```bash
python main.py download --url "https://example-photography.com/gallery/example/"
```

#### 4. 使用自定义配置文件
```bash
python main.py --config custom.yaml crawl
```

### 编程接口使用

#### 基本使用
```python
from src.scraper import PhotoExtractor
from src.gallery_crawler import GalleryCrawler

# 创建图集爬虫
crawler = GalleryCrawler()
links = crawler.run()

# 创建图片提取器
extractor = PhotoExtractor()
extractor.download_gallery("https://example-photography.com/gallery/example/")
```

#### 使用自定义配置
```python
from src.scraper import PhotoExtractor
from src.config import get_config

# 加载自定义配置
config = get_config("custom_config.yaml")
extractor = PhotoExtractor(config_file="custom_config.yaml")
```

#### 多站点切换
```python
from src.config import get_config

config = get_config()

# 查看所有可用站点
print([site['name'] for site in config.get_all_sites()])

# 切换站点
config.switch_site('another_site')
```

## 项目结构

```
gallery-image-extractor/
├── README.md
├── requirements.txt
├── config.yaml              # 主配置文件
├── config.example.yaml       # 配置文件示例
├── .gitignore
├── LICENSE
├── main.py                  # 命令行入口
├── src/
│   ├── __init__.py
│   ├── scraper.py          # 图片提取和下载（PhotoExtractor类）
│   ├── gallery_crawler.py  # 图集链接抓取
│   └── config.py           # 配置管理
├── data/
│   └── .gitkeep           # 数据目录
└── downloads/              # 下载目录（运行时创建）
```

## 配置说明

### 配置文件结构
项目使用 YAML 格式的配置文件 `config.yaml`，支持以下配置：

#### 网站配置（sites）
```yaml
sites:
  - name: "example_photography"              # 站点标识符
    base_url: "https://example-photography.com/"  # 网站基础URL
    photographer: "Example Photographer" # 摄影师名称
    download_folder: "example_galleries"    # 下载文件夹名称
    description: "Example Photography - 摄影作品展示"          # 可选描述
```

#### 全局设置（global）
- `max_scroll_rounds`: 最大滚动轮次
- `request_timeout`: 请求超时时间（秒）
- `download_timeout`: 下载超时时间（秒）
- `scroll_delay`: 滚动延迟（秒）
- `load_more_delay`: 加载更多按钮延迟（秒）
- `user_agent`: 用户代理字符串
- `invalid_image_keywords`: 无效图片关键词
- `excluded_link_keywords`: 排除的链接关键词
- `supported_image_extensions`: 支持的图片扩展名
- `log_level`: 日志级别

#### 路径配置（paths）
```yaml
paths:
  data_dir: "/custom/data/path"     # 自定义数据目录
  downloads_dir: "/custom/download" # 自定义下载目录
```

### 配置文件示例
详见 `config.example.yaml` 文件。

## 免责声明

本工具仅供学习和研究使用。使用时请遵守：
- 网站的robots.txt规则
- 相关法律法规
- 尊重网站服务条款

请勿用于商业用途或大量请求，避免对目标网站造成负担。

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 贡献

欢迎提交 Issue 和 Pull Request！

## 更新日志

### v2.0.0 - 配置化重构
- ✨ 新增 YAML 配置文件支持
- 🔧 重构配置系统，支持多站点
- 🏗️ 重构为通用摄影网站爬虫
- 📝 改进文档和使用说明
- 🔄 保持向后兼容性

### v1.0.0 - 初始版本
- 基本的图片抓取功能
- 图集链接提取
- 自动分类下载
