import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import time
import re
import json
from datetime import datetime
from tqdm import tqdm
import logging
import arxiv
import scholarly
from crossref import CrossRefAPIClient
import PyPDF2
import pdfplumber

class TargetedSuperconductorScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.setup_logging()
        
        # Target URLs from user's request
        self.target_urls = {
            'nature_article': 'https://www.nature.com/articles/s41586-023-06408-7',
            'arxiv_pdf': 'https://arxiv.org/pdf/1108.3028'
        }
        
        # Enhanced parameter extraction patterns for superconductors
        self.superconductor_patterns = {
            'transition_temperature': [
                r'T_c\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'critical temperature\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'superconducting transition\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'transition temperature\s*[=≈]\s*(\d+\.?\d*)\s*K',
                r'(\d{2,3})\s*K.*superconducting',
                r'superconducting.*(\d{2,3})\s*K'
            ],
            'pressure': [
                r'pressure\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
                r'P\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
                r'under\s+(\d+\.?\d*)\s*GPa',
                r'(\d+\.?\d*)\s*GPa.*pressure'
            ],
            'crystal_structure': [
                r'crystal structure[:\s]+([^.\n]+)',
                r'structure[:\s]+([^.\n]+)',
                r'space group[:\s]+([^.\n]+)',
                r'orthorhombic|tetragonal|monoclinic|cubic',
                r'Fmmm|P4/mmm|I4/mmm|Pmmm'
            ],
            'lattice_parameters': [
                r'([abc]\s*=\s*\d+\.?\d*\s*[ÅÅ])',
                r'lattice parameter[:\s]+([^.\n]+)',
                r'unit cell[:\s]+([^.\n]+)',
                r'a\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
                r'b\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
                r'c\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
                r'α\s*=\s*(\d+\.?\d*)°',
                r'β\s*=\s*(\d+\.?\d*)°',
                r'γ\s*=\s*(\d+\.?\d*)°'
            ],
            'composition': [
                r'composition[:\s]+([^.\n]+)',
                r'stoichiometry[:\s]+([^.\n]+)',
                r'chemical formula[:\s]+([^.\n]+)',
                r'La\d+Ni\d+O\d+',
                r'Pr\d+Ni\d+O\d+',
                r'Nd\d+Ni\d+O\d+',
                r'La3Ni2O7',
                r'PrNiO2',
                r'La2CuO4',
                r'YBa2Cu3O7'
            ],
            'resistivity': [
                r'resistivity[:\s]+([^.\n]+)',
                r'ρ\s*[=≈]\s*([^.\n]+)',
                r'resistance[:\s]+([^.\n]+)',
                r'R\s*[=≈]\s*([^.\n]+)'
            ],
            'magnetic_susceptibility': [
                r'magnetic susceptibility[:\s]+([^.\n]+)',
                r'χ\s*[=≈]\s*([^.\n]+)',
                r'susceptibility[:\s]+([^.\n]+)',
                r'diamagnetic response[:\s]+([^.\n]+)'
            ],
            'band_structure': [
                r'band structure[:\s]+([^.\n]+)',
                r'Fermi level[:\s]+([^.\n]+)',
                r'electronic structure[:\s]+([^.\n]+)',
                r'σ-bonding bands[:\s]+([^.\n]+)',
                r'd_{x^2-y^2}[:\s]+([^.\n]+)',
                r'd_{z^2}[:\s]+([^.\n]+)'
            ],
            'doping': [
                r'doping[:\s]+([^.\n]+)',
                r'doped with[:\s]+([^.\n]+)',
                r'x\s*=\s*(\d+\.?\d*)',
                r'oxygen content[:\s]+([^.\n]+)'
            ],
            'phase_diagram': [
                r'phase diagram[:\s]+([^.\n]+)',
                r'phase transition[:\s]+([^.\n]+)',
                r'critical point[:\s]+([^.\n]+)'
            ]
        }
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('targeted_scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def scrape_nature_article(self, url):
        """Scrape the specific Nature article on La3Ni2O7"""
        self.logger.info(f"Scraping Nature article: {url}")
        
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
            
            # Extract detailed parameters
            parameters = self.extract_superconductor_parameters(article_text)
            
            return {
                'source': 'Nature',
                'url': url,
                'title': title,
                'authors': author_list,
                'abstract': abstract,
                'publication_date': pub_date,
                'content_type': 'nickelate',
                'material_parameters': parameters
            }
            
        except Exception as e:
            self.logger.error(f"Error scraping Nature article {url}: {e}")
            return None
    
    def extract_pdf_text(self, pdf_url):
        """Extract text from PDF"""
        try:
            response = self.session.get(pdf_url)
            response.raise_for_status()
            
            # Try with pdfplumber first
            try:
                with pdfplumber.open(response.content) as pdf:
                    text = ""
                    for page in pdf.pages:
                        text += page.extract_text() + "\n"
                    return text
            except:
                # Fallback to PyPDF2
                import io
                pdf_file = io.BytesIO(response.content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
                
        except Exception as e:
            self.logger.error(f"Error extracting PDF text: {e}")
            return None
    
    def scrape_arxiv_pdf(self, pdf_url):
        """Scrape the specific arXiv PDF"""
        self.logger.info(f"Scraping arXiv PDF: {pdf_url}")
        
        try:
            text = self.extract_pdf_text(pdf_url)
            if text:
                # Extract parameters from the PDF
                parameters = self.extract_superconductor_parameters(text)
                
                return {
                    'source': 'arXiv PDF',
                    'url': pdf_url,
                    'title': 'Parameters from arXiv PDF 1108.3028',
                    'authors': ['PDF Analysis'],
                    'abstract': text[:500] + "..." if len(text) > 500 else text,
                    'publication_date': '2011-08-15',
                    'content_type': 'cuprate',
                    'material_parameters': parameters,
                    'full_text': text
                }
            
        except Exception as e:
            self.logger.error(f"Error scraping arXiv PDF {pdf_url}: {e}")
        
        return None
    
    def search_citations_nature(self, nature_url):
        """Search for citations of the Nature article"""
        self.logger.info(f"Searching citations for Nature article: {nature_url}")
        
        citations = []
        
        # Search Google Scholar for citations
        try:
            # Extract title from Nature article for better citation search
            response = self.session.get(nature_url)
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.find('h1')
            title_text = title.get_text().strip() if title else "La3Ni2O7 superconductivity"
            
            # Search for citations using the title
            search_query = f'"{title_text}"'
            
            # Use scholarly to search for citations
            search = scholarly.search_pubs(search_query)
            
            for pub in search:
                if hasattr(pub, 'citedby'):
                    cited_papers = pub.citedby
                    for cited in cited_papers:
                        # Check if the cited paper is relevant to superconductors
                        cited_title = cited.get('title', '').lower()
                        cited_abstract = cited.get('abstract', '').lower()
                        
                        relevant_keywords = ['nickelate', 'cuprate', 'superconductor', 'la3ni2o7', 'prnio2', 'ybco']
                        is_relevant = any(keyword in cited_title or keyword in cited_abstract for keyword in relevant_keywords)
                        
                        if is_relevant:
                            citations.append({
                                'title': cited.get('title', 'Unknown'),
                                'authors': cited.get('authors', []),
                                'year': cited.get('year', 'Unknown'),
                                'url': cited.get('url', ''),
                                'source': 'Google Scholar Citation',
                                'relevance': 'high' if any(keyword in cited_title for keyword in ['nickelate', 'la3ni2o7']) else 'medium'
                            })
        except Exception as e:
            self.logger.error(f"Error searching citations: {e}")
        
        return citations
    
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
            r'superconducting.*(\d{2,3})\s*K',
            r'(\d{2,3})\s*K.*transition'
        ]
        
        high_tc_values = []
        for pattern in high_tc_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            high_tc_values.extend(matches)
        
        if high_tc_values:
            # Filter for high temperatures (>30K)
            high_temperatures = []
            for tc in high_tc_values:
                try:
                    temp = float(tc)
                    if temp > 30:
                        high_temperatures.append(temp)
                except ValueError:
                    continue
            
            if high_temperatures:
                parameters['high_tc_temperatures'] = f"High Tc found: {', '.join(map(str, high_temperatures))} K"
        
        return parameters
    
    def search_additional_sources(self):
        """Search for articles from additional sources beyond arXiv"""
        self.logger.info("Searching additional sources for superconductor articles")
        
        additional_articles = []
        
        # Search for articles from Nature, Science, Physical Review Letters, etc.
        journal_searches = [
            "site:nature.com superconductor nickelate",
            "site:nature.com superconductor cuprate", 
            "site:science.org superconductor nickelate",
            "site:science.org superconductor cuprate",
            "site:prl.aps.org superconductor nickelate",
            "site:prl.aps.org superconductor cuprate",
            "site:prb.aps.org superconductor nickelate",
            "site:prb.aps.org superconductor cuprate"
        ]
        
        for search_query in journal_searches:
            try:
                # Use scholarly to search Google Scholar
                search = scholarly.scholarly.search_pubs(search_query)
                for i, result in enumerate(search):
                    if i >= 20:  # Limit per query
                        break
                    
                    article_data = {
                        'source': 'Journal',
                        'url': result.get('pub_url', ''),
                        'title': result.get('bib', {}).get('title', ''),
                        'authors': result.get('bib', {}).get('author', []),
                        'abstract': result.get('bib', {}).get('abstract', ''),
                        'publication_date': result.get('bib', {}).get('pub_year', ''),
                        'content_type': 'journal_article',
                        'parameters': self.extract_superconductor_parameters(
                            result.get('bib', {}).get('abstract', '') + ' ' + result.get('bib', {}).get('title', '')
                        )
                    }
                    additional_articles.append(article_data)
                    
            except Exception as e:
                self.logger.error(f"Error searching additional sources for {search_query}: {e}")
        
        return additional_articles

    def search_related_articles(self):
        """Search for related articles on nickelate and cuprate superconductors"""
        self.logger.info("Searching for related articles")
        
        # Comprehensive search queries covering all aspects of high-Tc superconductors
        search_queries = [
            # Nickelate superconductors
            "La3Ni2O7 superconductivity",
            "PrNiO2 superconductivity", 
            "nickelate superconductor high temperature",
            "nickelate superconductor pressure",
            "La3Ni2O7 pressure",
            "PrNiO2 pressure",
            "nickelate high Tc",
            "nickelate transition temperature",
            "La3Ni2O7 Tc",
            "PrNiO2 Tc",
            
            # Cuprate superconductors
            "cuprate superconductor high temperature",
            "cuprate superconductor pressure",
            "YBa2Cu3O7 superconductivity",
            "Bi2Sr2CaCu2O8 superconductivity",
            "cuprate high Tc",
            "cuprate transition temperature",
            "YBa2Cu3O7 Tc",
            "Bi2Sr2CaCu2O8 Tc",
            
            # General high-Tc superconductors
            "high temperature superconductor",
            "high Tc superconductor",
            "pressure induced superconductivity",
            "superconductor transition temperature",
            "superconductor critical temperature",
            "superconductor Tc",
            
            # Material-specific searches
            "La3Ni2O7 crystal structure",
            "PrNiO2 crystal structure",
            "YBa2Cu3O7 crystal structure",
            "nickelate crystal structure",
            "cuprate crystal structure",
            
            # Pressure studies
            "pressure superconductivity nickelate",
            "pressure superconductivity cuprate",
            "high pressure superconductor",
            "pressure induced transition",
            
            # Recent developments
            "nickelate superconductor 2023",
            "cuprate superconductor 2023",
            "high Tc superconductor 2023",
            "superconductor breakthrough 2023",
            "La3Ni2O7 2023",
            "PrNiO2 2023"
        ]
        
        articles = []
        seen_urls = set()  # To avoid duplicates
        
        for query in search_queries:
            self.logger.info(f"Searching for: {query}")
            
            # Search arXiv with higher result limit
            try:
                search = arxiv.Search(
                    query=query,
                    max_results=100,  # Increased from 20 to 100
                    sort_by=arxiv.SortCriterion.SubmittedDate
                )
                
                for result in search.results():
                    # Avoid duplicates
                    if result.entry_id in seen_urls:
                        continue
                    seen_urls.add(result.entry_id)
                    
                    content_text = (result.title + " " + result.summary).lower()
                    
                    # Expanded keyword lists for better relevance detection
                    nickelate_keywords = [
                        'nickelate', 'la3ni2o7', 'prnio2', 'ni', 'nickel', 
                        'la3ni2o6', 'la4ni3o10', 'lanio2', 'prnio2', 'ndnio2',
                        'lanio3', 'prnio3', 'ndnio3'
                    ]
                    cuprate_keywords = [
                        'cuprate', 'ybco', 'bi2sr2cacu2o8', 'cu', 'copper',
                        'yba2cu3o7', 'bi2sr2cacu2o8', 'la2cuo4', 'nd2cuo4',
                        'pr2cuo4', 'sm2cuo4', 'eu2cuo4'
                    ]
                    general_superconductor_keywords = [
                        'superconductor', 'superconductivity', 'superconducting',
                        'tc', 'transition temperature', 'critical temperature',
                        'high temperature', 'high tc', 'high-tc'
                    ]
                    
                    # Check if article is relevant
                    is_nickelate = any(keyword in content_text for keyword in nickelate_keywords)
                    is_cuprate = any(keyword in content_text for keyword in cuprate_keywords)
                    is_superconductor = any(keyword in content_text for keyword in general_superconductor_keywords)
                    
                    if is_nickelate or is_cuprate or is_superconductor:
                        # Determine content type
                        if is_nickelate:
                            content_type = 'nickelate'
                        elif is_cuprate:
                            content_type = 'cuprate'
                        else:
                            content_type = 'general_superconductor'
                        
                        article_data = {
                            'source': 'arXiv',
                            'url': result.entry_id,
                            'title': result.title,
                            'authors': [author.name for author in result.authors],
                            'abstract': result.summary,
                            'publication_date': result.published.strftime('%Y-%m-%d'),
                            'content_type': content_type,
                            'parameters': self.extract_superconductor_parameters(result.summary)
                        }
                        articles.append(article_data)
                        self.logger.info(f"Found relevant article: {result.title[:50]}...")
                        
            except Exception as e:
                self.logger.error(f"Error searching arXiv for {query}: {e}")
            
            time.sleep(1)  # Be respectful to servers
        
        self.logger.info(f"Total relevant articles found: {len(articles)}")
        return articles
    
    def run_targeted_search(self):
        """Run the targeted search focusing on specific articles and their citations"""
        self.logger.info("Starting targeted superconductor article search")
        
        all_results = []
        
        # 1. Scrape the Nature article
        nature_article = self.scrape_nature_article(self.target_urls['nature_article'])
        if nature_article:
            all_results.append(nature_article)
            self.logger.info("Successfully scraped Nature article")
        
        # 2. Scrape the arXiv PDF
        arxiv_pdf = self.scrape_arxiv_pdf(self.target_urls['arxiv_pdf'])
        if arxiv_pdf:
            all_results.append(arxiv_pdf)
            self.logger.info("Successfully scraped arXiv PDF")
        
        # 3. Search for citations of the Nature article
        citations = self.search_citations_nature(self.target_urls['nature_article'])
        for citation in citations:
            citation['material_parameters'] = self.extract_superconductor_parameters(
                citation.get('title', '') + ' ' + citation.get('abstract', '')
            )
            all_results.append(citation)
        
        # 4. Search for related articles
        related_articles = self.search_related_articles()
        all_results.extend(related_articles)
        
        # 5. Search for additional sources (Nature, Science, PRL, PRB)
        additional_articles = self.search_additional_sources()
        all_results.extend(additional_articles)
        
        # Process and save results
        df = self.save_results(all_results)
        self.print_summary(df)
        
        return df
    
    def save_results(self, articles, filename=None):
        """Save results to Excel and JSON files with enhanced formatting"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"targeted_superconductor_articles_{timestamp}"
        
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
            'band_structure', 'doping', 'phase_diagram', 'abstract'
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
    
    def print_summary(self, df):
        """Print a detailed summary of the results"""
        print("\n" + "="*80)
        print("TARGETED HIGH-TEMPERATURE SUPERCONDUCTOR SEARCH SUMMARY")
        print("="*80)
        
        print(f"\nTotal articles found: {len(df)}")
        print(f"Sources: {df['source'].value_counts().to_dict()}")
        print(f"Content types: {df['content_type'].value_counts().to_dict()}")
        
        # Summary of material parameters found
        param_columns = ['transition_temperature', 'high_tc_temperatures', 'pressure', 
                        'crystal_structure', 'lattice_parameters', 'composition', 
                        'resistivity', 'magnetic_susceptibility', 'band_structure', 
                        'doping', 'phase_diagram']
        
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
        
        # Show specific target articles
        print("\nTarget Articles Found:")
        target_articles = df[df['source'].isin(['Nature', 'arXiv PDF'])]
        for i, row in target_articles.iterrows():
            print(f"  {i+1}. {row['title'][:80]}... ({row['source']})")
        
        print("\nTop 5 Related Articles:")
        related_articles = df[~df['source'].isin(['Nature', 'arXiv PDF'])]
        for i, row in related_articles.head().iterrows():
            print(f"  {i+1}. {row['title'][:80]}... ({row['source']})")
        
        print("="*80)

if __name__ == "__main__":
    scraper = TargetedSuperconductorScraper()
    results_df = scraper.run_targeted_search() 