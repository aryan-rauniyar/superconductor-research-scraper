# Superconductor Research Scraper

A comprehensive web scraping tool designed to gather research data on superconductors from multiple academic sources including arXiv, Google Scholar, and various scientific databases.

## 🚀 Features

- **Multi-source scraping**: Collects data from arXiv, Google Scholar, and other scientific databases
- **Comprehensive data extraction**: Captures titles, abstracts, authors, publication dates, and more
- **Parameter-based filtering**: Filter results by date ranges, keywords, and other criteria
- **Data export**: Save results in JSON format for further analysis
- **Robust error handling**: Built-in retry mechanisms and error logging
- **Configurable scraping**: Adjustable delays and request limits

## 📋 Requirements

- Python 3.8+
- Virtual environment (recommended)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <your-github-repo-url>
   cd superconductor-scraper
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv scraper_env
   source scraper_env/bin/activate  # On Windows: scraper_env\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 📦 Dependencies

The project uses the following key libraries:
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `arxiv` - arXiv API integration
- `scholarly` - Google Scholar scraping
- `pandas` - Data manipulation
- `selenium` - Dynamic content scraping
- `fake_useragent` - User agent rotation

## 🎯 Usage

### Basic Usage

```python
from comprehensive_scraper import SuperconductorScraper

# Initialize scraper
scraper = SuperconductorScraper()

# Search for superconductor research
results = scraper.search_superconductors(
    keywords=["superconductor", "high-temperature"],
    start_date="2020-01-01",
    end_date="2024-12-31"
)

# Save results
scraper.save_results(results, "superconductor_research.json")
```

### Command Line Usage

```bash
python comprehensive_scraper.py --keywords "superconductor,high-temperature" --start-date 2020-01-01 --end-date 2024-12-31
```

## 📊 Output Format

Results are saved in JSON format with the following structure:

```json
{
  "title": "Research Paper Title",
  "authors": ["Author 1", "Author 2"],
  "abstract": "Paper abstract...",
  "publication_date": "2024-01-15",
  "source": "arXiv",
  "url": "https://arxiv.org/abs/...",
  "keywords": ["superconductor", "research"],
  "citations": 42
}
```

## ⚙️ Configuration

The scraper can be configured through:
- Command line arguments
- Environment variables
- Configuration files

Key parameters:
- `keywords`: Search terms
- `start_date`/`end_date`: Date range filtering
- `max_results`: Maximum number of results to collect
- `delay`: Delay between requests (seconds)

## 🔧 Customization

### Adding New Sources

To add new data sources, extend the `SuperconductorScraper` class:

```python
def scrape_new_source(self, query):
    # Implementation for new source
    pass
```

### Modifying Data Processing

Override the data processing methods to customize how results are formatted and filtered.

## 📝 Logging

The scraper provides comprehensive logging:
- Progress updates
- Error tracking
- Performance metrics
- Request statistics

Logs are saved to `comprehensive_scraper.log`.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and research purposes. Please respect the terms of service of the websites you're scraping and implement appropriate rate limiting. The authors are not responsible for any misuse of this tool.

## 🆘 Support

If you encounter any issues or have questions:
1. Check the existing issues
2. Create a new issue with detailed information
3. Include error logs and system information

## 📈 Performance Tips

- Use appropriate delays between requests
- Implement proxy rotation for large-scale scraping
- Monitor memory usage with large datasets
- Consider using async processing for better performance

## 🔒 Security Considerations

- Never commit API keys or credentials
- Use environment variables for sensitive data
- Implement proper rate limiting
- Respect robots.txt files 