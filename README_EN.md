# Gallery Image Extractor

English | [中文](README.md)

A universal photography website image crawler tool with multi-site configuration support, customizable through configuration files.

## Features

- 🕷️ Automatically crawl website gallery links
- 📸 Extract high-quality original images
- 📁 Download organized by gallery categories
- 🔄 Support for resumable downloads
- 🎯 Smart filtering of invalid images
- 🔧 Multi-site configuration support
- 📝 YAML configuration files
- 🔌 Plugin-based architecture

## Installation

### 1. Clone the project
```bash
git clone https://github.com/yourusername/gallery-image-extractor.git
cd gallery-image-extractor
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright browser
```bash
python -m playwright install firefox
```

### 5. Configure website information
Copy the example configuration file and modify as needed:
```bash
cp config.example.yaml config.yaml
```

Edit the `config.yaml` file to configure target website information:
```yaml
sites:
  - name: "example_photography"
    base_url: "https://example-photography.com/"
    photographer: "Example Photographer"
    download_folder: "example_galleries"
    description: "Example Photography - Photography Portfolio"

current_site: "example_photography"
```

## Usage

### Command Line Usage

#### 1. Get gallery links
```bash
python main.py crawl
```
Or use headless mode:
```bash
python main.py crawl --headless
```

#### 2. Download all galleries
```bash
python main.py download-all
```

#### 3. Download specific gallery
```bash
python main.py download --url "https://example-photography.com/gallery/example/"
```

#### 4. Use custom configuration file
```bash
python main.py --config custom.yaml crawl
```

### Programming Interface Usage

#### Basic usage
```python
from src.scraper import PhotoExtractor
from src.gallery_crawler import GalleryCrawler

# Create gallery crawler
crawler = GalleryCrawler()
links = crawler.run()

# Create image extractor
extractor = PhotoExtractor()
extractor.download_gallery("https://example-photography.com/gallery/example/")
```

#### Using custom configuration
```python
from src.scraper import PhotoExtractor
from src.config import get_config

# Load custom configuration
config = get_config("custom_config.yaml")
extractor = PhotoExtractor(config_file="custom_config.yaml")
```

#### Multi-site switching
```python
from src.config import get_config

config = get_config()

# View all available sites
print([site['name'] for site in config.get_all_sites()])

# Switch site
config.switch_site('another_site')
```

## Project Structure

```
gallery-image-extractor/
├── README.md
├── README_EN.md
├── requirements.txt
├── config.yaml              # Main configuration file
├── config.example.yaml       # Configuration file example
├── .gitignore
├── LICENSE
├── main.py                  # Command line entry point
├── src/
│   ├── __init__.py
│   ├── scraper.py          # Image extraction and download (PhotoExtractor class)
│   ├── gallery_crawler.py  # Gallery link crawling
│   └── config.py           # Configuration management
├── data/
│   └── .gitkeep           # Data directory
└── downloads/              # Download directory (created at runtime)
```

## Configuration

### Configuration file structure
The project uses YAML format configuration file `config.yaml`, supporting the following configurations:

#### Website configuration (sites)
```yaml
sites:
  - name: "example_photography"              # Site identifier
    base_url: "https://example-photography.com/"  # Website base URL
    photographer: "Example Photographer" # Photographer name
    download_folder: "example_galleries"    # Download folder name
    description: "Example Photography - Photography Portfolio"          # Optional description
```

#### Global settings (global)
- `max_scroll_rounds`: Maximum scroll rounds
- `request_timeout`: Request timeout (seconds)
- `download_timeout`: Download timeout (seconds)
- `scroll_delay`: Scroll delay (seconds)
- `load_more_delay`: Load more button delay (seconds)
- `user_agent`: User agent string
- `invalid_image_keywords`: Invalid image keywords
- `excluded_link_keywords`: Excluded link keywords
- `supported_image_extensions`: Supported image extensions
- `log_level`: Log level

#### Path configuration (paths)
```yaml
paths:
  data_dir: "/custom/data/path"     # Custom data directory
  downloads_dir: "/custom/download" # Custom download directory
```

### Configuration file example
See `config.example.yaml` file for details.

## Disclaimer

This tool is for learning and research purposes only. Please comply with:
- Website robots.txt rules
- Relevant laws and regulations
- Respect website terms of service

Do not use for commercial purposes or large-scale requests to avoid burdening target websites.

## License

MIT License - See [LICENSE](LICENSE) file for details

## Contributing

Issues and Pull Requests are welcome!

## Changelog

### v2.0.0 - Configuration Refactoring
- ✨ Added YAML configuration file support
- 🔧 Refactored configuration system with multi-site support
- 🏗️ Refactored to universal photography website crawler
- 📝 Improved documentation and usage instructions
- 🔄 Maintained backward compatibility

### v1.0.0 - Initial Version
- Basic image crawling functionality
- Gallery link extraction
- Automatic categorized download
