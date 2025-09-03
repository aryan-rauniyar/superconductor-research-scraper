#!/usr/bin/env python3
"""
High-Temperature Superconductor Web Scraper
===========================================

This script runs a targeted search for nickelate and cuprate superconductor articles,
focusing on the specific Nature article and arXiv PDF mentioned by the user.

Usage:
    python run_scraper.py
"""

import sys
import os
from datetime import datetime

def main():
    print("="*80)
    print("HIGH-TEMPERATURE SUPERCONDUCTOR WEB SCRAPER")
    print("="*80)
    print()
    print("This scraper will search for:")
    print("1. The Nature article on La3Ni2O7 superconductivity")
    print("2. The arXiv PDF 1108.3028 for cuprate parameters")
    print("3. Citations and related articles")
    print("4. Extract material parameters from all sources")
    print()
    
    try:
        # Import the targeted scraper
        from targeted_superconductor_scraper import TargetedSuperconductorScraper
        
        print("Starting targeted search...")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Create scraper instance
        scraper = TargetedSuperconductorScraper()
        
        # Run the targeted search
        results_df = scraper.run_targeted_search()
        
        print()
        print("="*80)
        print("SEARCH COMPLETED SUCCESSFULLY!")
        print("="*80)
        print()
        print("Results have been saved to:")
        print("- Excel file: targeted_superconductor_articles_[timestamp].xlsx")
        print("- JSON file: targeted_superconductor_articles_[timestamp].json")
        print("- Log file: targeted_scraper.log")
        print()
        print(f"Total articles found: {len(results_df)}")
        print()
        print("Key parameters extracted:")
        param_columns = ['transition_temperature', 'high_tc_temperatures', 'pressure', 
                        'crystal_structure', 'lattice_parameters', 'composition']
        
        for param in param_columns:
            if param in results_df.columns:
                non_null_count = results_df[param].notna().sum()
                if non_null_count > 0:
                    print(f"  - {param}: {non_null_count} articles")
        
        print()
        print("Check the generated files for detailed results!")
        
    except ImportError as e:
        print(f"Error: Could not import required modules. {e}")
        print("Please install required dependencies:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error during scraping: {e}")
        print("Check the log file for details.")
        sys.exit(1)

if __name__ == "__main__":
    main() 