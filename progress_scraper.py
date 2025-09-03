#!/usr/bin/env python3
"""
Progress-Tracking High-Temperature Superconductor Web Scraper
==========================================================

This script searches for 50 articles with clear progress indicators.
Shows real-time progress: 0/50 -> 1/50 -> 2/50 -> ... -> 50/50

Usage:
    python progress_scraper.py
"""

import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import time
import re
import json
from datetime import datetime
import logging
import arxiv
import sys

class ProgressSuperconductorScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.setup_logging()
        
        # Focused search queries for speed
        self.search_queries = [
            "La3Ni2O7 superconductivity",
            "PrNiO2 superconductivity",
            "nickelate superconductor",
            "cuprate superconductor",
            "YBa2Cu3O7 superconductivity",
            "high temperature superconductor",
            "pressure induced superconductivity",
            "La3Ni2O7 pressure",
            "PrNiO2 pressure",
            "cuprate high Tc",
            "La3Ni2O6 superconductivity",
            "La4Ni3O10 superconductivity",
            "Bi2Sr2CaCu2O8 superconductivity",
            "La2CuO4 superconductivity",
            "Nd2CuO4 superconductivity"
        ]
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('progress_scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def print_progress(self, current, total, title=""):
        """Print progress with clear indicator"""
        progress_bar = "█" * (current * 20 // total) + "░" * (20 - (current * 20 // total))
        print(f"\r[{progress_bar}] {current}/{total} articles found {title}", end="", flush=True)
        if current == total:
            print()  # New line when complete
    
    def extract_superconductor_parameters(self, text):
        """Extract superconductor parameters from text"""
        parameters = {}
        
        # Transition temperature patterns
        tc_patterns = [
            r'T_c\s*[=≈]\s*(\d+\.?\d*)\s*K',
            r'critical temperature\s*[=≈]\s*(\d+\.?\d*)\s*K',
            r'superconducting transition\s*[=≈]\s*(\d+\.?\d*)\s*K',
            r'transition temperature\s*[=≈]\s*(\d+\.?\d*)\s*K',
            r'(\d{2,3})\s*K.*superconducting',
            r'superconducting.*(\d{2,3})\s*K'
        ]
        
        transition_temps = []
        for pattern in tc_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            transition_temps.extend(matches)
        
        if transition_temps:
            parameters['transition_temperature'] = transition_temps
        
        # Pressure patterns
        pressure_patterns = [
            r'pressure\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
            r'P\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
            r'under\s+(\d+\.?\d*)\s*GPa',
            r'(\d+\.?\d*)\s*GPa.*pressure'
        ]
        
        pressures = []
        for pattern in pressure_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            pressures.extend(matches)
        
        if pressures:
            parameters['pressure'] = pressures
        
        # Crystal structure patterns
        structure_patterns = [
            r'crystal structure[:\s]+([^.\n]+)',
            r'structure[:\s]+([^.\n]+)',
            r'space group[:\s]+([^.\n]+)',
            r'orthorhombic|tetragonal|monoclinic|cubic',
            r'Fmmm|P4/mmm|I4/mmm|Pmmm'
        ]
        
        structures = []
        for pattern in structure_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            structures.extend(matches)
        
        if structures:
            parameters['crystal_structure'] = structures
        
        # Composition patterns
        composition_patterns = [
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
        ]
        
        compositions = []
        for pattern in composition_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            compositions.extend(matches)
        
        if compositions:
            parameters['composition'] = compositions
        
        return parameters
    
    def search_arxiv_with_progress(self):
        """Search arXiv with clear progress indicators"""
        print("="*80)
        print("PROGRESS-TRACKING SUPERCONDUCTOR SCRAPER")
        print("="*80)
        print("Target: 50 articles")
        print("Starting search...")
        print()
        
        all_articles = []
        seen_urls = set()
        target_count = 50
        
        # Initial progress display
        self.print_progress(0, target_count, "Starting search...")
        
        for query in self.search_queries:
            if len(all_articles) >= target_count:
                break
                
            print(f"\nSearching: {query}")
            
            try:
                search = arxiv.Search(
                    query=query,
                    max_results=30,  # Get more results per query
                    sort_by=arxiv.SortCriterion.SubmittedDate
                )
                
                for result in search.results():
                    if len(all_articles) >= target_count:
                        break
                        
                    if result.entry_id in seen_urls:
                        continue
                    seen_urls.add(result.entry_id)
                    
                    content_text = (result.title + " " + result.summary).lower()
                    
                    # Keyword lists
                    nickelate_keywords = [
                        'nickelate', 'la3ni2o7', 'prnio2', 'ni', 'nickel', 
                        'la3ni2o6', 'la4ni3o10', 'lanio2', 'prnio2', 'ndnio2'
                    ]
                    cuprate_keywords = [
                        'cuprate', 'ybco', 'bi2sr2cacu2o8', 'cu', 'copper',
                        'yba2cu3o7', 'bi2sr2cacu2o8', 'la2cuo4', 'nd2cuo4'
                    ]
                    general_superconductor_keywords = [
                        'superconductor', 'superconductivity', 'superconducting',
                        'tc', 'transition temperature', 'critical temperature',
                        'high temperature', 'high tc', 'high-tc'
                    ]
                    
                    # Check relevance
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
                        all_articles.append(article_data)
                        
                        # Update progress with article title
                        title_short = result.title[:40] + "..." if len(result.title) > 40 else result.title
                        self.print_progress(len(all_articles), target_count, f"✓ {title_short}")
                        
                        # Log to file
                        self.logger.info(f"Found article {len(all_articles)}/50: {result.title}")
                
                time.sleep(0.3)  # Short delay
                
            except Exception as e:
                self.logger.error(f"Error searching arXiv for {query}: {e}")
                print(f"\nError with query '{query}': {e}")
        
        print(f"\n\n✅ SEARCH COMPLETE!")
        print(f"Total articles found: {len(all_articles)}")
        return all_articles
    
    def save_results(self, articles):
        """Save results to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"progress_superconductor_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(articles, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to: {filename}")
        return filename
    
    def print_summary(self, articles):
        """Print summary of results"""
        print("\n" + "="*80)
        print("SEARCH RESULTS SUMMARY")
        print("="*80)
        
        print(f"\nTotal articles found: {len(articles)}")
        
        # Count by content type
        content_types = {}
        for article in articles:
            content_type = article.get('content_type', 'unknown')
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        print("\nArticles by type:")
        for content_type, count in content_types.items():
            print(f"  - {content_type}: {count} articles")
        
        # Count articles with parameters
        articles_with_params = 0
        for article in articles:
            if article.get('parameters'):
                articles_with_params += 1
        
        print(f"\nArticles with extracted parameters: {articles_with_params}")
        
        # Show some key parameters found
        all_tc_values = []
        all_pressures = []
        
        for article in articles:
            params = article.get('parameters', {})
            if 'transition_temperature' in params:
                all_tc_values.extend(params['transition_temperature'])
            if 'pressure' in params:
                all_pressures.extend(params['pressure'])
        
        if all_tc_values:
            print(f"\nTransition temperatures found: {len(all_tc_values)} values")
            print(f"  Range: {min(all_tc_values)} - {max(all_tc_values)} K")
        
        if all_pressures:
            print(f"Pressure values found: {len(all_pressures)} values")
            print(f"  Range: {min(all_pressures)} - {max(all_pressures)} GPa")
        
        # Show first few articles
        print(f"\nFirst 5 articles found:")
        for i, article in enumerate(articles[:5]):
            print(f"  {i+1}. {article['title']}")
            print(f"     Type: {article['content_type']}")
            print(f"     Date: {article['publication_date']}")
            print()
    
    def run_progress_search(self):
        """Run the search with progress tracking"""
        # Search arXiv with progress
        articles = self.search_arxiv_with_progress()
        
        # Save results
        filename = self.save_results(articles)
        
        # Print summary
        self.print_summary(articles)
        
        print(f"\n✅ All done! Results saved to: {filename}")
        return articles

def main():
    scraper = ProgressSuperconductorScraper()
    scraper.run_progress_search()

if __name__ == "__main__":
    main()