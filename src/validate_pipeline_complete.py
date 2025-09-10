#!/usr/bin/env python3
"""
Validate the complete pipeline execution and generate comprehensive report.
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import re

def setup_logging(log_file: Path) -> logging.Logger:
    """Setup logging configuration."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # File handler
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.INFO)
    
    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger

def validate_manifest(manifest_file: Path, logger: logging.Logger) -> Dict:
    """Validate the manifest and check all processing steps."""
    if not manifest_file.exists():
        logger.error(f"Manifest file not found: {manifest_file}")
        return {'status': 'error', 'message': 'Manifest file not found'}
    
    with open(manifest_file, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    
    validation = {
        'total_diagrams': manifest['total_diagrams'],
        'extraction': {'success': 0, 'failed': []},
        'image_generation': {'success': 0, 'failed': []},
        'errors': []
    }
    
    for diagram in manifest['diagrams']:
        # Check extraction
        if diagram['status'] == 'extracted':
            validation['extraction']['success'] += 1
        else:
            validation['extraction']['failed'].append(diagram['mermaid_file'])
        
        # Check image generation
        if 'image_status' in diagram:
            if diagram['image_status'] == 'success':
                validation['image_generation']['success'] += 1
            else:
                validation['image_generation']['failed'].append(diagram['image_file'])
                if 'error' in diagram:
                    validation['errors'].append(f"{diagram['image_file']}: {diagram['error']}")
    
    return validation

def validate_markdown_scaling(markdown_file: Path, logger: logging.Logger) -> Dict:
    """Validate that all images have proper scaling attributes."""
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all image references
    pattern = r'!\[([^\]]*)\]\(([^\)]+\.png)\)(\{[^}]+\})?'
    matches = re.findall(pattern, content)
    
    validation = {
        'total_images': len(matches),
        'with_scaling': 0,
        'without_scaling': [],
        'scaling_types': {}
    }
    
    for alt_text, image_name, scaling in matches:
        if scaling:
            validation['with_scaling'] += 1
            if scaling not in validation['scaling_types']:
                validation['scaling_types'][scaling] = []
            validation['scaling_types'][scaling].append(image_name)
        else:
            validation['without_scaling'].append(image_name)
    
    validation['all_scaled'] = len(validation['without_scaling']) == 0
    
    return validation

def validate_output_files(pdf_dir: Path, word_dir: Path, logger: logging.Logger) -> Dict:
    """Validate that output files were generated."""
    validation = {
        'pdf': {},
        'word': {}
    }
    
    # Check PDF files
    pdf_files = list(pdf_dir.glob('*.pdf'))
    validation['pdf']['count'] = len(pdf_files)
    validation['pdf']['files'] = []
    
    for pdf_file in pdf_files:
        size = pdf_file.stat().st_size
        validation['pdf']['files'].append({
            'name': pdf_file.name,
            'size': size,
            'size_readable': f"{size:,} bytes"
        })
    
    # Check Word files
    word_files = list(word_dir.glob('*.docx'))
    validation['word']['count'] = len(word_files)
    validation['word']['files'] = []
    
    for word_file in word_files:
        size = word_file.stat().st_size
        validation['word']['files'].append({
            'name': word_file.name,
            'size': size,
            'size_readable': f"{size:,} bytes"
        })
    
    return validation

def generate_summary_report(validations: Dict, logger: logging.Logger) -> Dict:
    """Generate a comprehensive summary report."""
    report = {
        'timestamp': datetime.now().isoformat(),
        'pipeline_status': 'SUCCESS',
        'phases': {
            'extraction': {},
            'image_generation': {},
            'scaling': {},
            'document_generation': {}
        },
        'issues': []
    }
    
    # Extraction phase
    if 'manifest' in validations:
        manifest_val = validations['manifest']
        report['phases']['extraction'] = {
            'total': manifest_val['total_diagrams'],
            'success': manifest_val['extraction']['success'],
            'failed': len(manifest_val['extraction']['failed'])
        }
        
        # Image generation phase
        report['phases']['image_generation'] = {
            'total': manifest_val['total_diagrams'],
            'success': manifest_val['image_generation']['success'],
            'failed': len(manifest_val['image_generation']['failed'])
        }
        
        if manifest_val['extraction']['failed']:
            report['issues'].append(f"Failed extractions: {manifest_val['extraction']['failed']}")
        if manifest_val['image_generation']['failed']:
            report['issues'].append(f"Failed image generations: {manifest_val['image_generation']['failed']}")
    
    # Scaling phase
    if 'scaling' in validations:
        scaling_val = validations['scaling']
        report['phases']['scaling'] = {
            'total_images': scaling_val['total_images'],
            'with_scaling': scaling_val['with_scaling'],
            'without_scaling': len(scaling_val['without_scaling']),
            'all_scaled': scaling_val['all_scaled']
        }
        
        if not scaling_val['all_scaled']:
            report['issues'].append(f"Images without scaling: {scaling_val['without_scaling']}")
            report['pipeline_status'] = 'WARNING'
    
    # Document generation phase
    if 'outputs' in validations:
        outputs_val = validations['outputs']
        report['phases']['document_generation'] = {
            'pdf': {
                'count': outputs_val['pdf']['count'],
                'files': [f['name'] for f in outputs_val['pdf']['files']]
            },
            'word': {
                'count': outputs_val['word']['count'],
                'files': [f['name'] for f in outputs_val['word']['files']]
            }
        }
        
        if outputs_val['pdf']['count'] == 0:
            report['issues'].append("No PDF files generated")
            report['pipeline_status'] = 'FAILED'
        if outputs_val['word']['count'] == 0:
            report['issues'].append("No Word files generated")
            report['pipeline_status'] = 'FAILED'
    
    # Set overall status
    if report['issues'] and report['pipeline_status'] == 'SUCCESS':
        report['pipeline_status'] = 'WARNING'
    
    return report

def main():
    """Main validation process."""
    # Setup paths
    work_dir = Path('docs/markdown_mermaid')
    pdf_dir = Path('docs/pdf')
    word_dir = Path('docs/word')
    log_dir = Path('logs')
    
    # Setup logging
    log_file = log_dir / f"validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = setup_logging(log_file)
    
    logger.info("=" * 60)
    logger.info("PHASE 6: PIPELINE VALIDATION")
    logger.info("=" * 60)
    
    validations = {}
    
    # Validate manifest
    logger.info("Validating manifest...")
    manifest_file = work_dir / 'test-diagrams_manifest.json'
    validations['manifest'] = validate_manifest(manifest_file, logger)
    
    # Validate markdown scaling
    logger.info("Validating markdown scaling...")
    markdown_file = work_dir / 'test-diagrams.md'
    validations['scaling'] = validate_markdown_scaling(markdown_file, logger)
    
    # Validate output files
    logger.info("Validating output files...")
    validations['outputs'] = validate_output_files(pdf_dir, word_dir, logger)
    
    # Generate summary report
    report = generate_summary_report(validations, logger)
    
    # Save validation report
    report_file = log_dir / f"pipeline_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    
    # Log summary
    logger.info("=" * 60)
    logger.info("VALIDATION SUMMARY")
    logger.info(f"Pipeline Status: {report['pipeline_status']}")
    logger.info("-" * 40)
    
    logger.info("Phase Results:")
    for phase_name, phase_data in report['phases'].items():
        logger.info(f"  {phase_name.replace('_', ' ').title()}:")
        for key, value in phase_data.items():
            if isinstance(value, dict):
                logger.info(f"    {key}: {value}")
            else:
                logger.info(f"    {key}: {value}")
    
    if report['issues']:
        logger.info("-" * 40)
        logger.info("Issues Found:")
        for issue in report['issues']:
            logger.info(f"  - {issue}")
    
    logger.info("-" * 40)
    logger.info(f"Validation report saved: {report_file}")
    logger.info(f"Log file: {log_file}")
    logger.info("=" * 60)
    
    return report

if __name__ == "__main__":
    import json
    report = main()
    print(json.dumps(report, indent=2))