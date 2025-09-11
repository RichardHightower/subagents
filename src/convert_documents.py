#!/usr/bin/env python3
"""
Convert markdown files to PDF and Word formats using pandoc.
Phase 5 of the enhanced Mermaid-to-PDF/Word pipeline.
Runs pandoc from docs/markdown_mermaid/ directory with --verbose flag.
"""

import os
import json
import subprocess
import logging
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def check_pandoc_installation() -> bool:
    """Check if pandoc is installed."""
    try:
        result = subprocess.run(['pandoc', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            logger.info(f"Pandoc version: {version_line}")
            return True
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
    
    logger.error("Pandoc not found. Please install pandoc from https://pandoc.org/")
    return False


def convert_to_pdf(md_file: Path, output_dir: Path, working_dir: Path) -> Dict:
    """
    Convert markdown file to PDF using pandoc.
    
    Args:
        md_file: Path to the markdown file
        output_dir: Directory to save the PDF
        working_dir: Directory to run pandoc from (for relative image paths)
        
    Returns:
        Dictionary with conversion results
    """
    pdf_filename = md_file.stem + ".pdf"
    pdf_path = output_dir / pdf_filename
    
    # Make paths relative to working directory
    relative_input = os.path.relpath(md_file, working_dir)
    relative_output = os.path.relpath(pdf_path, working_dir)
    
    # Prepare pandoc command with verbose flag
    # Try to use wkhtmltopdf if available, otherwise fall back to default
    cmd = [
        'pandoc',
        relative_input,
        '-o', relative_output,
        '--verbose',
        '--toc',  # Table of contents
        '--toc-depth=3',
        '--highlight-style=tango',
        '--metadata', 'papersize=letter'
    ]
    
    try:
        logger.info(f"  Converting to PDF: {pdf_filename}")
        logger.debug(f"  Working directory: {working_dir}")
        logger.debug(f"  Command: {' '.join(cmd)}")
        
        # Run pandoc from the markdown_mermaid directory
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(working_dir)  # Critical: run from this directory
        )
        
        if result.returncode == 0 and pdf_path.exists():
            file_size = pdf_path.stat().st_size
            logger.info(f"    ✓ PDF generated successfully ({file_size:,} bytes)")
            if result.stderr:  # Verbose output goes to stderr
                logger.debug(f"    Pandoc output: {result.stderr[:500]}")
            return {
                "status": "success",
                "format": "pdf",
                "input": md_file.name,
                "output": pdf_filename,
                "size_bytes": file_size
            }
        else:
            logger.error(f"    ✗ PDF generation failed")
            if result.stderr:
                logger.error(f"    Error: {result.stderr[:1000]}")
            return {
                "status": "failed",
                "format": "pdf",
                "input": md_file.name,
                "error": result.stderr or "Unknown error"
            }
    
    except subprocess.TimeoutExpired:
        logger.error(f"    ✗ PDF generation timed out")
        return {
            "status": "timeout",
            "format": "pdf",
            "input": md_file.name,
            "error": "Conversion timed out after 60 seconds"
        }
    
    except Exception as e:
        logger.error(f"    ✗ Exception: {e}")
        return {
            "status": "error",
            "format": "pdf",
            "input": md_file.name,
            "error": str(e)
        }


def convert_to_word(md_file: Path, output_dir: Path, working_dir: Path) -> Dict:
    """
    Convert markdown file to Word (docx) using pandoc.
    
    Args:
        md_file: Path to the markdown file
        output_dir: Directory to save the Word document
        working_dir: Directory to run pandoc from (for relative image paths)
        
    Returns:
        Dictionary with conversion results
    """
    docx_filename = md_file.stem + ".docx"
    docx_path = output_dir / docx_filename
    
    # Make paths relative to working directory
    relative_input = os.path.relpath(md_file, working_dir)
    relative_output = os.path.relpath(docx_path, working_dir)
    
    # Prepare pandoc command with verbose flag
    cmd = [
        'pandoc',
        relative_input,
        '-o', relative_output,
        '--verbose',
        '--toc',  # Table of contents
        '--toc-depth=3',
        '--highlight-style=tango'
    ]
    
    try:
        logger.info(f"  Converting to Word: {docx_filename}")
        logger.debug(f"  Working directory: {working_dir}")
        logger.debug(f"  Command: {' '.join(cmd)}")
        
        # Run pandoc from the markdown_mermaid directory
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(working_dir)  # Critical: run from this directory
        )
        
        if result.returncode == 0 and docx_path.exists():
            file_size = docx_path.stat().st_size
            logger.info(f"    ✓ Word document generated successfully ({file_size:,} bytes)")
            if result.stderr:  # Verbose output goes to stderr
                logger.debug(f"    Pandoc output: {result.stderr[:500]}")
            return {
                "status": "success",
                "format": "docx",
                "input": md_file.name,
                "output": docx_filename,
                "size_bytes": file_size
            }
        else:
            logger.error(f"    ✗ Word generation failed")
            if result.stderr:
                logger.error(f"    Error: {result.stderr[:1000]}")
            return {
                "status": "failed",
                "format": "docx",
                "input": md_file.name,
                "error": result.stderr or "Unknown error"
            }
    
    except subprocess.TimeoutExpired:
        logger.error(f"    ✗ Word generation timed out")
        return {
            "status": "timeout",
            "format": "docx",
            "input": md_file.name,
            "error": "Conversion timed out after 60 seconds"
        }
    
    except Exception as e:
        logger.error(f"    ✗ Exception: {e}")
        return {
            "status": "error",
            "format": "docx",
            "input": md_file.name,
            "error": str(e)
        }


def main():
    """Main conversion function."""
    # Check pandoc installation
    if not check_pandoc_installation():
        return
    
    # Setup paths
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    working_dir = base_dir / "docs" / "markdown_mermaid"  # Run pandoc from here
    pdf_dir = base_dir / "docs" / "pdf"
    word_dir = base_dir / "docs" / "word"
    
    # Create output directories
    pdf_dir.mkdir(parents=True, exist_ok=True)
    word_dir.mkdir(parents=True, exist_ok=True)
    
    # Get markdown files to convert
    markdown_files = list(working_dir.glob("*.md"))
    # Exclude sanitized versions and manifests
    markdown_files = [f for f in markdown_files 
                     if not f.stem.endswith('_sanitized')]
    
    if not markdown_files:
        logger.warning(f"No markdown files found in {working_dir}")
        return
    
    logger.info(f"Found {len(markdown_files)} markdown files to convert")
    logger.info(f"Working directory: {working_dir}")
    
    # Process each file
    conversion_results = []
    pdf_success = 0
    pdf_failed = 0
    word_success = 0
    word_failed = 0
    
    for md_file in sorted(markdown_files):
        logger.info(f"\nProcessing: {md_file.name}")
        
        # Convert to PDF
        pdf_result = convert_to_pdf(md_file, pdf_dir, working_dir)
        conversion_results.append(pdf_result)
        if pdf_result["status"] == "success":
            pdf_success += 1
        else:
            pdf_failed += 1
        
        # Convert to Word
        word_result = convert_to_word(md_file, word_dir, working_dir)
        conversion_results.append(word_result)
        if word_result["status"] == "success":
            word_success += 1
        else:
            word_failed += 1
    
    # Save conversion manifest
    manifest = {
        "total_files": len(markdown_files),
        "pdf_successful": pdf_success,
        "pdf_failed": pdf_failed,
        "word_successful": word_success,
        "word_failed": word_failed,
        "results": conversion_results
    }
    
    manifest_path = working_dir / "conversion_manifest.json"
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2)
        logger.info(f"\nSaved conversion manifest to {manifest_path}")
    except Exception as e:
        logger.error(f"Error saving manifest: {e}")
    
    # Summary
    logger.info(f"\nDocument conversion complete:")
    logger.info(f"  Total files processed: {len(markdown_files)}")
    logger.info(f"  PDF conversions:")
    logger.info(f"    Successful: {pdf_success}")
    logger.info(f"    Failed: {pdf_failed}")
    logger.info(f"  Word conversions:")
    logger.info(f"    Successful: {word_success}")
    logger.info(f"    Failed: {word_failed}")
    logger.info(f"  Output directories:")
    logger.info(f"    PDF: {pdf_dir}")
    logger.info(f"    Word: {word_dir}")
    
    if pdf_failed > 0 or word_failed > 0:
        logger.warning(f"\n⚠ Some conversions failed. Check conversion_manifest.json for details")


if __name__ == "__main__":
    main()