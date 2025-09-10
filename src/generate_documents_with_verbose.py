#!/usr/bin/env python3
"""
Generate PDF and Word documents from markdown with verbose logging.
"""
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict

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

def generate_document(input_file: Path, output_file: Path, format: str, logger: logging.Logger) -> Dict:
    """Generate PDF or Word document from markdown."""
    # Build pandoc command with verbose flag
    # When running from the working directory, use just the filename
    cmd = [
        'pandoc',
        input_file.name,  # Just the filename, not the full path
        '-o', str(output_file.absolute()),  # Full path for output
        '--verbose',  # Add verbose flag for validation
        '--pdf-engine=xelatex' if format == 'pdf' else '',
        '--metadata', 'title=Test Diagrams - Mermaid Showcase',
        '--metadata', 'author=Documentation Pipeline',
        '--metadata', f'date={datetime.now().strftime("%Y-%m-%d")}',
        '--toc',  # Add table of contents
        '--toc-depth=2'
    ]
    
    # Remove empty strings from command
    cmd = [c for c in cmd if c]
    
    # Log the exact command being executed
    logger.info(f"Executing command from {input_file.parent}:")
    logger.info(f"  {' '.join(cmd)}")
    
    try:
        # Run pandoc from the markdown_mermaid directory
        result = subprocess.run(
            cmd,
            cwd=input_file.parent,  # Run from docs/markdown_mermaid/
            capture_output=True,
            text=True,
            check=True
        )
        
        # Log verbose output
        if result.stderr:
            logger.info("Pandoc verbose output:")
            for line in result.stderr.split('\n'):
                if line.strip():
                    logger.info(f"  {line}")
        
        # Check if output file was created
        if output_file.exists():
            file_size = output_file.stat().st_size
            logger.info(f"✓ Generated: {output_file} (size: {file_size:,} bytes)")
            return {
                'status': 'success',
                'file': str(output_file),
                'format': format,
                'size': file_size,
                'command': ' '.join(cmd),
                'working_dir': str(input_file.parent)
            }
        else:
            logger.error(f"✗ Failed to generate: {output_file}")
            return {
                'status': 'failed',
                'file': str(output_file),
                'format': format,
                'error': 'Output file not created',
                'command': ' '.join(cmd),
                'working_dir': str(input_file.parent)
            }
            
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ Error generating {format.upper()}: {e.stderr}")
        return {
            'status': 'error',
            'file': str(output_file),
            'format': format,
            'error': e.stderr,
            'command': ' '.join(cmd),
            'working_dir': str(input_file.parent)
        }

def main():
    """Main document generation process."""
    # Setup paths
    work_dir = Path('docs/markdown_mermaid')
    pdf_dir = Path('docs/pdf')
    word_dir = Path('docs/word')
    log_dir = Path('logs')
    
    # Create output directories
    pdf_dir.mkdir(parents=True, exist_ok=True)
    word_dir.mkdir(parents=True, exist_ok=True)
    
    # Setup logging
    log_file = log_dir / f"document_generation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = setup_logging(log_file)
    
    logger.info("=" * 60)
    logger.info("PHASE 5: DOCUMENT GENERATION")
    logger.info("=" * 60)
    
    # Input file
    input_file = work_dir / 'test-diagrams.md'
    logger.info(f"Input file: {input_file}")
    logger.info(f"Working directory: {work_dir}")
    
    results = []
    
    # Generate PDF
    logger.info("-" * 40)
    logger.info("Generating PDF...")
    pdf_output = pdf_dir / 'test-diagrams.pdf'
    pdf_result = generate_document(input_file, pdf_output, 'pdf', logger)
    results.append(pdf_result)
    
    # Generate Word
    logger.info("-" * 40)
    logger.info("Generating Word document...")
    word_output = word_dir / 'test-diagrams.docx'
    word_result = generate_document(input_file, word_output, 'docx', logger)
    results.append(word_result)
    
    # Summary
    logger.info("=" * 60)
    logger.info("DOCUMENT GENERATION SUMMARY")
    success_count = sum(1 for r in results if r['status'] == 'success')
    logger.info(f"Total documents generated: {len(results)}")
    logger.info(f"Successful: {success_count}")
    logger.info(f"Failed: {len(results) - success_count}")
    
    for result in results:
        if result['status'] == 'success':
            logger.info(f"  ✓ {result['format'].upper()}: {result['file']} ({result['size']:,} bytes)")
        else:
            logger.info(f"  ✗ {result['format'].upper()}: Failed - {result.get('error', 'Unknown error')}")
    
    logger.info(f"Log file: {log_file}")
    logger.info("=" * 60)
    
    return {
        'total': len(results),
        'success': success_count,
        'failed': len(results) - success_count,
        'results': results
    }

if __name__ == "__main__":
    import json
    summary = main()
    print(json.dumps(summary, indent=2))