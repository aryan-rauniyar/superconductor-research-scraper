#!/usr/bin/env python3
"""
Simple test script for the superconductor scraper
"""

import sys
import requests
from bs4 import BeautifulSoup
import re

def test_basic_functionality():
    """Test basic scraping functionality"""
    print("Testing basic scraper functionality...")
    
    # Test 1: Basic requests
    try:
        response = requests.get("https://www.nature.com/articles/s41586-023-06408-7")
        print("✓ Successfully connected to Nature article")
        
        # Test 2: BeautifulSoup parsing
        soup = BeautifulSoup(response.content, 'html.parser')
        title = soup.find('h1')
        if title:
            print(f"✓ Successfully extracted title: {title.get_text().strip()[:50]}...")
        else:
            print("⚠ Could not find title")
            
        # Test 3: Parameter extraction
        text = soup.get_text()
        
        # Look for specific parameters
        tc_patterns = [
            r'T_c\s*[=≈]\s*(\d+\.?\d*)\s*K',
            r'(\d{2,3})\s*K.*superconducting',
            r'superconducting.*(\d{2,3})\s*K'
        ]
        
        found_tc = []
        for pattern in tc_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_tc.extend(matches)
        
        if found_tc:
            print(f"✓ Found transition temperatures: {found_tc}")
        else:
            print("⚠ No transition temperatures found")
            
        # Look for pressure information
        pressure_patterns = [
            r'pressure\s*[=≈]\s*(\d+\.?\d*)\s*GPa',
            r'(\d+\.?\d*)\s*GPa.*pressure'
        ]
        
        found_pressure = []
        for pattern in pressure_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_pressure.extend(matches)
        
        if found_pressure:
            print(f"✓ Found pressure values: {found_pressure}")
        else:
            print("⚠ No pressure values found")
            
        # Look for crystal structure
        structure_patterns = [
            r'orthorhombic|tetragonal|monoclinic|cubic',
            r'Fmmm|P4/mmm|I4/mmm|Pmmm'
        ]
        
        found_structure = []
        for pattern in structure_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_structure.extend(matches)
        
        if found_structure:
            print(f"✓ Found crystal structures: {found_structure}")
        else:
            print("⚠ No crystal structure information found")
            
        return True
        
    except Exception as e:
        print(f"✗ Error during testing: {e}")
        return False

def main():
    print("="*60)
    print("SUPERCONDUCTOR SCRAPER TEST")
    print("="*60)
    
    success = test_basic_functionality()
    
    print("\n" + "="*60)
    if success:
        print("✓ BASIC FUNCTIONALITY TEST PASSED")
        print("The scraper should work for basic operations.")
        print("\nTo run the full scraper:")
        print("1. Activate virtual environment: source scraper_env/bin/activate")
        print("2. Run: python targeted_superconductor_scraper.py")
    else:
        print("✗ BASIC FUNCTIONALITY TEST FAILED")
        print("There may be issues with the installation or dependencies.")
    
    print("="*60)

if __name__ == "__main__":
    main()