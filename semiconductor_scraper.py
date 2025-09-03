import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import json
from datetime import datetime
from tqdm import tqdm
import logging
import arxiv
import scholarly
from crossref import Works

class SemiconductorScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.results = []
        self.setup_logging()
        
        # Enhanced parameter extraction patterns for superconductors
        self.superconductor_patterns = {
            'transition_temperature': [
                r'T_c\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'critical temperature\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'superconducting transition\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'transition temperature\s*[=≈]\s*(\d+\.?\d*)\s*K'
            ],
            'pressure': [
                r'pressure\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
                r'P\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
                r'under\s+(\d+\.?\d*)\s*GPa'
            ],
            'crystal_structure': [
                r'crystal structure[:\s]+([^.\n]+)',
                r'structure[:\s]+([^.\n]+)',
                r'space group[:\s]+([^.\n]+)',
                r'orthorhombic|tetragonal|monoclinic|cubic'
            ],
            'lattice_parameters': [
                r'([abc]\s*=\s*\d+\.?\d*\s*[ÅÅ])',
                r'lattice parameter[:\s]+([^.\n]+)',
                r'unit cell[:\s]+([^.\n]+)',
                r'a\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
                r'b\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
                r'c\s*=\s*(\d+\.?\d*)\s*[ÅÅ]'
            ],
            'composition': [
                r'composition[:\s]+([^.\n]+)',
                r'stoichiometry[:\s]+([^.\n]+)',
                r'chemical formula[:\s]+([^.\n]+)',
                r'La\d+Ni\d+O\d+',
                r'Pr\d+Ni\d+O\d+',
                r'Nd\d+Ni\d+O\d+'
            ],
            'resistivity': [
                r'resistivity[:\s]+([^.\n]+)',
                r'ρ\s*[=≈]\s*([^.\n]+)',
                r'resistance[:\s]+([^.\n]+)'
            ],
            'magnetic_susceptibility': [
                r'magnetic susceptibility[:\s]+([^.\n]+)',
                r'χ\s*[=≈]\s*([^.\n]+)',
                r'susceptibility[:\s]+([^.\n]+)'
            ],
            'band_structure': [
                r'band structure[:\s]+([^.\n]+)',
                r'Fermi level[:\s]+([^.\n]+)',
                r'electronic structure[:\s]+([^.\n]+)'
            ],
            'doping': [
                r'doping[:\s]+([^.\n]+)',
                r'doped with[:\s]+([^.\n]+)',
                r'x\s*=\s*(\d+\.?\d*)'
            ]
        }
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_selenium_driver(self):
        """Setup Selenium WebDriver for dynamic content"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    
    def search_nature_articles(self, query, max_results=50):
        """Search Nature articles for nickelate/cuprate semiconductors"""
        self.logger.info(f"Searching Nature articles for: {query}")
        
        base_url = "https://www.nature.com/search"
        params = {
            'q': query,
            'journal': '',
            'order': 'relevance'
        }
        
        try:
            response = self.session.get(base_url, params=params)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            articles = []
            article_links = soup.find_all('a', href=re.compile(r'/articles/'))
            
            for link in article_links[:max_results]:
                article_url = "https://www.nature.com" + link['href']
                article_data = self.scrape_nature_article(article_url)
                if article_data:
                    articles.append(article_data)
                    time.sleep(1)  # Be respectful to the server
                    
            return articles
            
        except Exception as e:
            self.logger.error(f"Error searching Nature articles: {e}")
            return []
    
    def scrape_nature_article(self, url):
        """Scrape individual Nature article with enhanced parameter extraction"""
        try:
            response = self.session.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract article information
            title = soup.find('h1')
            title = title.get_text().strip() if title else "No title found"
            
            authors = soup.find_all('a', href=re.compile(r'/authors/'))
            author_list = [author.get_text().strip() for author in authors]
            
            abstract = soup.find('div', {'data-testid': 'abstract'})
            abstract = abstract.get_text().strip() if abstract else "No abstract found"
            
            # Extract publication date
            date_elem = soup.find('time')
            pub_date = date_elem.get('datetime') if date_elem else "No date found"
            
            # Get full article text for parameter extraction
            article_text = soup.get_text()
            
            # Check if article contains nickelate/cuprate content
            content_text = article_text.lower()
            nickelate_keywords = ['nickelate', 'ni', 'r_n+1ni_no_', 'r_{n+1}ni_no_', 'la3ni2o7', 'prnio2']
            cuprate_keywords = ['cuprate', 'cu', 'cuo', 'cuprate superconductor', 'ybco', 'bi2sr2cacu2o8']
            
            is_relevant = any(keyword in content_text for keyword in nickelate_keywords + cuprate_keywords)
            
            if is_relevant:
                # Extract detailed parameters
                parameters = self.extract_superconductor_parameters(article_text)
                
                return {
                    'source': 'Nature',
                    'url': url,
                    'title': title,
                    'authors': author_list,
                    'abstract': abstract,
                    'publication_date': pub_date,
                    'content_type': 'nickelate' if any(keyword in content_text for keyword in nickelate_keywords) else 'cuprate',
                    'material_parameters': parameters
                }
            
        except Exception as e:
            self.logger.error(f"Error scraping Nature article {url}: {e}")
        
        return None
    
    def search_arxiv_papers(self, query, max_results=50):
        """Search arXiv papers for nickelate/cuprate semiconductors"""
        self.logger.info(f"Searching arXiv papers for: {query}")
        
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )
        
        articles = []
        for result in search.results():
            # Check if paper is relevant
            content_text = (result.title + " " + result.summary).lower()
            nickelate_keywords = ['nickelate', 'ni', 'r_n+1ni_no_', 'r_{n+1}ni_no_', 'la3ni2o7', 'prnio2']
            cuprate_keywords = ['cuprate', 'cu', 'cuo', 'cuprate superconductor', 'ybco', 'bi2sr2cacu2o8']
            
            is_relevant = any(keyword in content_text for keyword in nickelate_keywords + cuprate_keywords)
            
            if is_relevant:
                # Try to get full text for better parameter extraction
                full_text = self.get_arxiv_full_text(result.entry_id)
                
                article_data = {
                    'source': 'arXiv',
                    'url': result.entry_id,
                    'title': result.title,
                    'authors': [author.name for author in result.authors],
                    'abstract': result.summary,
                    'publication_date': result.published.strftime('%Y-%m-%d'),
                    'content_type': 'nickelate' if any(keyword in content_text for keyword in nickelate_keywords) else 'cuprate',
                    'material_parameters': self.extract_superconductor_parameters(full_text if full_text else result.summary)
                }
                articles.append(article_data)
        
        return articles
    
    def get_arxiv_full_text(self, arxiv_url):
        """Attempt to get full text from arXiv PDF"""
        try:
            # Convert arXiv URL to PDF URL
            pdf_url = arxiv_url.replace('/abs/', '/pdf/') + '.pdf'
            response = self.session.get(pdf_url)
            if response.status_code == 200:
                # For now, return a placeholder - PDF text extraction would require additional libraries
                return "PDF content available"
        except Exception as e:
            self.logger.error(f"Error getting arXiv full text: {e}")
        return None
    
    def search_science_direct(self, query, max_results=50):
        """Search ScienceDirect articles"""
        self.logger.info(f"Searching ScienceDirect articles for: {query}")
        
        base_url = "https://www.sciencedirect.com/search"
        params = {
            'qs': query,
            'show': max_results
        }
        
        try:
            response = self.session.get(base_url, params=params)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            articles = []
            article_links = soup.find_all('a', href=re.compile(r'/science/article/'))
            
            for link in article_links[:max_results]:
                article_url = "https://www.sciencedirect.com" + link['href']
                article_data = self.scrape_science_direct_article(article_url)
                if article_data:
                    articles.append(article_data)
                    time.sleep(1)
                    
            return articles
            
        except Exception as e:
            self.logger.error(f"Error searching ScienceDirect articles: {e}")
            return []
    
    def scrape_science_direct_article(self, url):
        """Scrape individual ScienceDirect article"""
        try:
            response = self.session.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title = soup.find('h1', {'class': 'title-text'})
            title = title.get_text().strip() if title else "No title found"
            
            authors = soup.find_all('a', {'class': 'author'})
            author_list = [author.get_text().strip() for author in authors]
            
            abstract = soup.find('div', {'class': 'abstract'})
            abstract = abstract.get_text().strip() if abstract else "No abstract found"
            
            content_text = soup.get_text().lower()
            nickelate_keywords = ['nickelate', 'ni', 'r_n+1ni_no_', 'r_{n+1}ni_no_', 'la3ni2o7', 'prnio2']
            cuprate_keywords = ['cuprate', 'cu', 'cuo', 'cuprate superconductor', 'ybco', 'bi2sr2cacu2o8']
            
            is_relevant = any(keyword in content_text for keyword in nickelate_keywords + cuprate_keywords)
            
            if is_relevant:
                return {
                    'source': 'ScienceDirect',
                    'url': url,
                    'title': title,
                    'authors': author_list,
                    'abstract': abstract,
                    'publication_date': 'No date found',
                    'content_type': 'nickelate' if any(keyword in content_text for keyword in nickelate_keywords) else 'cuprate',
                    'material_parameters': self.extract_superconductor_parameters(soup.get_text())
                }
            
        except Exception as e:
            self.logger.error(f"Error scraping ScienceDirect article {url}: {e}")
        
        return None
    
    def extract_superconductor_parameters(self, text):
        """Enhanced extraction of superconductor-specific parameters"""
        parameters = {}
        
        for param_name, patterns in self.superconductor_patterns.items():
            values = []
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                values.extend(matches)
            
            if values:
                # Remove duplicates and clean up
                unique_values = list(set([v.strip() for v in values if v.strip()]))
                parameters[param_name] = '; '.join(unique_values) if unique_values else None
            else:
                parameters[param_name] = None
        
        # Additional specific extractions for high-Tc superconductors
        # Look for high transition temperatures (>30K)
        high_tc_patterns = [
            r'T_c\s*[=≈]\s*(\d{2,3})\s*K',  # 2-3 digit temperatures
            r'(\d{2,3})\s*K.*superconducting',
            r'superconducting.*(\d{2,3})\s*K'
        ]
        
        high_tc_values = []
        for pattern in high_tc_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            high_tc_values.extend(matches)
        
        if high_tc_values:
            # Filter for high temperatures (>30K)
            high_temperatures = [float(tc) for tc in high_tc_values if tc.isdigit() and float(tc) > 30]
            if high_temperatures:
                parameters['high_tc_temperatures'] = f"High Tc found: {', '.join(map(str, high_temperatures))} K"
        
        return parameters
    
    def search_citations(self, target_url):
        """Search for citations of a specific paper"""
        self.logger.info(f"Searching citations for: {target_url}")
        
        citations = []
        
        # Search Google Scholar for citations
        try:
            search_query = f'"{target_url}"'
            search = scholarly.search_pubs(search_query)
            
            for pub in search:
                if hasattr(pub, 'citedby'):
                    cited_papers = pub.citedby
                    for cited in cited_papers:
                        citations.append({
                            'title': cited.get('title', 'Unknown'),
                            'authors': cited.get('authors', []),
                            'year': cited.get('year', 'Unknown'),
                            'url': cited.get('url', ''),
                            'source': 'Google Scholar Citation'
                        })
        except Exception as e:
            self.logger.error(f"Error searching citations: {e}")
        
        return citations
    
    def search_all_sources(self, max_results_per_source=30):
        """Search all sources for nickelate and cuprate articles with focus on high-Tc"""
        self.logger.info("Starting comprehensive search across all sources")
        
        # Enhanced search queries focusing on high-Tc superconductors
        search_queries = [
            "nickelate superconductor high temperature",
            "cuprate superconductor high temperature", 
            "La3Ni2O7 superconductivity",
            "PrNiO2 superconductivity",
            "nickelate Tc > 30K",
            "cuprate Tc > 77K",
            "high temperature superconductor nickelate",
            "high temperature superconductor cuprate",
            "pressure induced superconductivity nickelate",
            "pressure induced superconductivity cuprate"
        ]
        
        all_articles = []
        
        for query in search_queries:
            self.logger.info(f"Searching for: {query}")
            
            # Search Nature
            nature_articles = self.search_nature_articles(query, max_results_per_source)
            all_articles.extend(nature_articles)
            
            # Search arXiv
            arxiv_articles = self.search_arxiv_papers(query, max_results_per_source)
            all_articles.extend(arxiv_articles)
            
            # Search ScienceDirect
            science_direct_articles = self.search_science_direct(query, max_results_per_source)
            all_articles.extend(science_direct_articles)
            
            time.sleep(2)  # Be respectful to servers
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_articles = []
        for article in all_articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_articles.append(article)
        
        self.logger.info(f"Found {len(unique_articles)} unique articles")
        return unique_articles
    
    def process_articles(self, articles):
        """Process articles and extract material parameters"""
        self.logger.info("Processing articles and extracting material parameters")
        
        processed_articles = []
        
        for article in tqdm(articles, desc="Processing articles"):
            # If material_parameters already exists, use it; otherwise extract from text
            if 'material_parameters' not in article:
                text_for_analysis = f"{article['title']} {article['abstract']}"
                article['material_parameters'] = self.extract_superconductor_parameters(text_for_analysis)
            
            processed_articles.append(article)
        
        return processed_articles
    
    def save_results(self, articles, filename=None):
        """Save results to Excel and JSON files with enhanced formatting"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"superconductor_articles_{timestamp}"
        
        # Save to Excel with better formatting
        df = pd.DataFrame(articles)
        
        # Flatten material parameters
        if 'material_parameters' in df.columns:
            param_df = pd.json_normalize(df['material_parameters'])
            df = pd.concat([df.drop('material_parameters', axis=1), param_df], axis=1)
        
        # Reorder columns for better readability
        column_order = [
            'title', 'authors', 'source', 'content_type', 'publication_date', 'url',
            'transition_temperature', 'high_tc_temperatures', 'pressure', 'crystal_structure',
            'lattice_parameters', 'composition', 'resistivity', 'magnetic_susceptibility',
            'band_structure', 'doping', 'abstract'
        ]
        
        # Only include columns that exist in the dataframe
        existing_columns = [col for col in column_order if col in df.columns]
        df = df[existing_columns]
        
        df.to_excel(f"{filename}.xlsx", index=False)
        
        # Save to JSON
        with open(f"{filename}.json", 'w') as f:
            json.dump(articles, f, indent=2, default=str)
        
        self.logger.info(f"Results saved to {filename}.xlsx and {filename}.json")
        
        return df
    
    def run_comprehensive_search(self):
        """Run the complete search and analysis pipeline"""
        self.logger.info("Starting comprehensive superconductor article search")
        
        # Search all sources
        articles = self.search_all_sources()
        
        # Process articles
        processed_articles = self.process_articles(articles)
        
        # Save results
        df = self.save_results(processed_articles)
        
        # Print summary
        self.print_summary(df)
        
        return df
    
    def print_summary(self, df):
        """Print a detailed summary of the results"""
        print("\n" + "="*80)
        print("HIGH-TEMPERATURE SUPERCONDUCTOR ARTICLE SEARCH SUMMARY")
        print("="*80)
        
        print(f"\nTotal articles found: {len(df)}")
        print(f"Sources: {df['source'].value_counts().to_dict()}")
        print(f"Content types: {df['content_type'].value_counts().to_dict()}")
        
        # Summary of material parameters found
        param_columns = ['transition_temperature', 'high_tc_temperatures', 'pressure', 
                        'crystal_structure', 'lattice_parameters', 'composition', 
                        'resistivity', 'magnetic_susceptibility', 'band_structure', 'doping']
        
        print("\nMaterial Parameters Found:")
        for param in param_columns:
            if param in df.columns:
                non_null_count = df[param].notna().sum()
                if non_null_count > 0:
                    print(f"  {param}: {non_null_count} articles")
        
        # Show articles with high transition temperatures
        if 'high_tc_temperatures' in df.columns:
            high_tc_articles = df[df['high_tc_temperatures'].notna()]
            if len(high_tc_articles) > 0:
                print(f"\nArticles with High Tc (>30K): {len(high_tc_articles)}")
                for i, row in high_tc_articles.head().iterrows():
                    print(f"  {i+1}. {row['title'][:80]}... ({row['high_tc_temperatures']})")
        
        print("\nTop 5 Articles by Relevance:")
        for i, row in df.head().iterrows():
            print(f"  {i+1}. {row['title'][:80]}... ({row['source']})")
        
        print("="*80)

if __name__ == "__main__":
    scraper = SemiconductorScraper()
    results_df = scraper.run_comprehensive_search() 