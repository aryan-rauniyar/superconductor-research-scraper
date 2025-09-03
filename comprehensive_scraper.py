#!/usr/bin/env python3
"""
Comprehensive High-Temperature Superconductor Web Scraper
=======================================================

This script searches for a comprehensive list of articles related to:
- Nickelate superconductors (La3Ni2O7, PrNiO2, etc.)
- Cuprate superconductors (YBa2Cu3O7, Bi2Sr2CaCu2O8, etc.)
- High-temperature superconductors
- Pressure-induced superconductivity
- Recent developments in superconductivity

Usage:
    python comprehensive_scraper.py
"""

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

class ComprehensiveSuperconductorScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.setup_logging()
        
        # Comprehensive search queries
        self.search_queries = [
            # Nickelate superconductors
            "La3Ni2O7 superconductivity",
            "PrNiO2 superconductivity",
            "nickelate superconductor",
            "La3Ni2O7 pressure",
            "PrNiO2 pressure",
            "nickelate high Tc",
            "La3Ni2O7 Tc",
            "PrNiO2 Tc",
            "La3Ni2O6 superconductivity",
            "La4Ni3O10 superconductivity",
            
            # Cuprate superconductors
            "cuprate superconductor",
            "YBa2Cu3O7 superconductivity",
            "Bi2Sr2CaCu2O8 superconductivity",
            "cuprate high Tc",
            "YBa2Cu3O7 Tc",
            "Bi2Sr2CaCu2O8 Tc",
            "La2CuO4 superconductivity",
            "Nd2CuO4 superconductivity",
            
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
            "PrNiO2 2023",
            
            # Additional specific materials
            "iron-based superconductor",
            "pnictide superconductor",
            "heavy fermion superconductor",
            "organic superconductor",
            "hydride superconductor",
            "hydrogen sulfide superconductor"
        ]
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('comprehensive_scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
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
    
    def search_arxiv_comprehensive(self):
        """Search arXiv comprehensively for superconductor articles"""
        self.logger.info("Starting comprehensive arXiv search")
        
        all_articles = []
        seen_urls = set()
        
        for query in tqdm(self.search_queries, desc="Searching arXiv"):
            self.logger.info(f"Searching for: {query}")
            
            try:
                search = arxiv.Search(
                    query=query,
                    max_results=50,  # Increased limit
                    sort_by=arxiv.SortCriterion.SubmittedDate
                )
                
                for result in search.results():
                    if result.entry_id in seen_urls:
                        continue
                    seen_urls.add(result.entry_id)
                    
                    content_text = (result.title + " " + result.summary).lower()
                    
                    # Expanded keyword lists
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
                        self.logger.info(f"Found relevant article: {result.title[:50]}...")
                
                time.sleep(1)  # Be respectful to servers
                
            except Exception as e:
                self.logger.error(f"Error searching arXiv for {query}: {e}")
        
        self.logger.info(f"Total relevant articles found: {len(all_articles)}")
        return all_articles
    
    def save_results(self, articles):
        """Save results to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comprehensive_superconductor_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(articles, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Results saved to: {filename}")
        return filename
    
    def print_summary(self, articles):
        """Print summary of results"""
        print("\n" + "="*80)
        print("COMPREHENSIVE SUPERCONDUCTOR SEARCH RESULTS")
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
    
    def run_comprehensive_search(self):
        """Run the comprehensive search"""
        print("="*80)
        print("COMPREHENSIVE HIGH-TEMPERATURE SUPERCONDUCTOR SCRAPER")
        print("="*80)
        print()
        print("This scraper will search for:")
        print("1. Nickelate superconductors (La3Ni2O7, PrNiO2, etc.)")
        print("2. Cuprate superconductors (YBa2Cu3O7, Bi2Sr2CaCu2O8, etc.)")
        print("3. High-temperature superconductors")
        print("4. Pressure-induced superconductivity")
        print("5. Recent developments in superconductivity")
        print()
        
        print("Starting comprehensive search...")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Search arXiv comprehensively
        articles = self.search_arxiv_comprehensive()
        
        # Save results
        filename = self.save_results(articles)
        
        # Print summary
        self.print_summary(articles)
        
        print(f"\nResults saved to: {filename}")
        print("Check the generated file for detailed results!")
        
        return articles

def main():
    scraper = ComprehensiveSuperconductorScraper()
    scraper.run_comprehensive_search()

if __name__ == "__main__":
    main()