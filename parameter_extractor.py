#!/usr/bin/env python3
"""
Parameter Extraction Script for Superconductor Articles
====================================================

This script goes through all the articles found and extracts relevant parameters
from each article's abstract and title.

Usage:
    python parameter_extractor.py
"""

import json
import re
import time
from datetime import datetime
import logging

class ParameterExtractor:
    def __init__(self):
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('parameter_extraction.log'),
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
            r'superconducting.*(\d{2,3})\s*K',
            r'T_c\s*of\s*(\d+\.?\d*)\s*K',
            r'(\d+\.?\d*)\s*K.*T_c',
            r'(\d+\.?\d*)\s*K.*transition',
            r'transition.*(\d+\.?\d*)\s*K',
            r'(\d+)\s*K.*superconductivity',
            r'superconductivity.*(\d+)\s*K'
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
            r'(\d+\.?\d*)\s*GPa.*pressure',
            r'pressure.*(\d+\.?\d*)\s*GPa',
            r'(\d+\.?\d*)\s*GPa.*P',
            r'P\s*=\s*(\d+\.?\d*)\s*GPa',
            r'(\d+\.?\d*)\s*GPa'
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
            r'Fmmm|P4/mmm|I4/mmm|Pmmm',
            r'orthorhombic structure',
            r'tetragonal structure',
            r'cubic structure',
            r'monoclinic structure'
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
            r'YBa2Cu3O7',
            r'Bi2Sr2CaCu2O8',
            r'La3Ni2O6',
            r'La4Ni3O10',
            r'La2CuO4',
            r'Nd2CuO4'
        ]
        
        compositions = []
        for pattern in composition_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            compositions.extend(matches)
        
        if compositions:
            parameters['composition'] = compositions
        
        # Lattice parameters
        lattice_patterns = [
            r'([abc]\s*=\s*\d+\.?\d*\s*[ÅÅ])',
            r'lattice parameter[:\s]+([^.\n]+)',
            r'unit cell[:\s]+([^.\n]+)',
            r'a\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
            r'b\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
            r'c\s*=\s*(\d+\.?\d*)\s*[ÅÅ]',
            r'α\s*=\s*(\d+\.?\d*)°',
            r'β\s*=\s*(\d+\.?\d*)°',
            r'γ\s*=\s*(\d+\.?\d*)°'
        ]
        
        lattice_params = []
        for pattern in lattice_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            lattice_params.extend(matches)
        
        if lattice_params:
            parameters['lattice_parameters'] = lattice_params
        
        # Resistivity patterns
        resistivity_patterns = [
            r'resistivity[:\s]+([^.\n]+)',
            r'ρ\s*[=≈]\s*([^.\n]+)',
            r'resistance[:\s]+([^.\n]+)',
            r'R\s*[=≈]\s*([^.\n]+)',
            r'electrical resistivity',
            r'resistivity measurement'
        ]
        
        resistivity_data = []
        for pattern in resistivity_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            resistivity_data.extend(matches)
        
        if resistivity_data:
            parameters['resistivity'] = resistivity_data
        
        # Magnetic susceptibility patterns
        susceptibility_patterns = [
            r'magnetic susceptibility[:\s]+([^.\n]+)',
            r'χ\s*[=≈]\s*([^.\n]+)',
            r'susceptibility[:\s]+([^.\n]+)',
            r'diamagnetic response[:\s]+([^.\n]+)',
            r'magnetic measurement',
            r'susceptibility measurement'
        ]
        
        susceptibility_data = []
        for pattern in susceptibility_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            susceptibility_data.extend(matches)
        
        if susceptibility_data:
            parameters['magnetic_susceptibility'] = susceptibility_data
        
        # Band structure patterns
        band_patterns = [
            r'band structure[:\s]+([^.\n]+)',
            r'Fermi level[:\s]+([^.\n]+)',
            r'electronic structure[:\s]+([^.\n]+)',
            r'σ-bonding bands[:\s]+([^.\n]+)',
            r'd_{x^2-y^2}[:\s]+([^.\n]+)',
            r'd_{z^2}[:\s]+([^.\n]+)',
            r'electronic band',
            r'Fermi surface'
        ]
        
        band_data = []
        for pattern in band_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            band_data.extend(matches)
        
        if band_data:
            parameters['band_structure'] = band_data
        
        # Doping patterns
        doping_patterns = [
            r'doping[:\s]+([^.\n]+)',
            r'doped with[:\s]+([^.\n]+)',
            r'x\s*=\s*(\d+\.?\d*)',
            r'doping level',
            r'doping concentration'
        ]
        
        doping_data = []
        for pattern in doping_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            doping_data.extend(matches)
        
        if doping_data:
            parameters['doping'] = doping_data
        
        return parameters
    
    def process_articles_file(self, filename):
        """Process articles from a JSON file and extract parameters"""
        print(f"Processing file: {filename}")
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            
            print(f"Found {len(articles)} articles to process")
            
            processed_articles = []
            articles_with_params = 0
            
            for i, article in enumerate(articles):
                # Combine title and abstract for parameter extraction
                text_to_analyze = f"{article.get('title', '')} {article.get('abstract', '')}"
                
                # Extract parameters
                extracted_params = self.extract_superconductor_parameters(text_to_analyze)
                
                # Update article with extracted parameters
                article['parameters'] = extracted_params
                
                # Count articles with parameters
                if extracted_params:
                    articles_with_params += 1
                    self.logger.info(f"Article {i+1}/{len(articles)}: Found parameters - {list(extracted_params.keys())}")
                
                processed_articles.append(article)
                
                # Progress indicator
                if (i + 1) % 10 == 0:
                    print(f"Processed {i+1}/{len(articles)} articles...")
            
            print(f"✅ Processing complete!")
            print(f"Total articles: {len(articles)}")
            print(f"Articles with parameters: {articles_with_params}")
            
            return processed_articles
            
        except Exception as e:
            self.logger.error(f"Error processing file {filename}: {e}")
            return []
    
    def save_processed_results(self, articles, original_filename):
        """Save processed results with parameters"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create new filename with parameters
        base_name = original_filename.replace('.json', '')
        filename = f"{base_name}_with_parameters_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(articles, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to: {filename}")
        return filename
    
    def print_parameter_summary(self, articles):
        """Print summary of extracted parameters"""
        print("\n" + "="*80)
        print("PARAMETER EXTRACTION SUMMARY")
        print("="*80)
        
        # Count parameters by type
        param_counts = {}
        all_tc_values = []
        all_pressures = []
        all_compositions = []
        
        for article in articles:
            params = article.get('parameters', {})
            for param_type, values in params.items():
                if param_type not in param_counts:
                    param_counts[param_type] = 0
                param_counts[param_type] += 1
                
                # Collect specific parameter values
                if param_type == 'transition_temperature':
                    all_tc_values.extend(values)
                elif param_type == 'pressure':
                    all_pressures.extend(values)
                elif param_type == 'composition':
                    all_compositions.extend(values)
        
        print(f"\nArticles with extracted parameters: {len([a for a in articles if a.get('parameters')])}")
        
        print("\nParameter types found:")
        for param_type, count in param_counts.items():
            print(f"  - {param_type}: {count} articles")
        
        if all_tc_values:
            print(f"\nTransition temperatures found: {len(all_tc_values)} values")
            print(f"  Range: {min(all_tc_values)} - {max(all_tc_values)} K")
            print(f"  Sample values: {all_tc_values[:10]}")
        
        if all_pressures:
            print(f"\nPressure values found: {len(all_pressures)} values")
            print(f"  Range: {min(all_pressures)} - {max(all_pressures)} GPa")
            print(f"  Sample values: {all_pressures[:10]}")
        
        if all_compositions:
            print(f"\nCompositions found: {len(all_compositions)} values")
            print(f"  Sample compositions: {all_compositions[:10]}")
    
    def run_parameter_extraction(self):
        """Run parameter extraction on all article files"""
        print("="*80)
        print("PARAMETER EXTRACTION FOR SUPERCONDUCTOR ARTICLES")
        print("="*80)
        
        # List of files to process
        files_to_process = [
            'fast_superconductor_results_20250728_171821.json',
            'comprehensive_superconductor_results_20250728_161558.json'
        ]
        
        for filename in files_to_process:
            print(f"\n{'='*60}")
            print(f"Processing: {filename}")
            print(f"{'='*60}")
            
            # Process articles
            processed_articles = self.process_articles_file(filename)
            
            if processed_articles:
                # Save results
                output_filename = self.save_processed_results(processed_articles, filename)
                
                # Print summary
                self.print_parameter_summary(processed_articles)
                
                print(f"\n✅ Completed processing {filename}")
                print(f"Results saved to: {output_filename}")
            else:
                print(f"❌ Failed to process {filename}")
        
        print(f"\n{'='*80}")
        print("ALL PARAMETER EXTRACTION COMPLETE!")
        print(f"{'='*80}")

def main():
    extractor = ParameterExtractor()
    extractor.run_parameter_extraction()

if __name__ == "__main__":
    main()