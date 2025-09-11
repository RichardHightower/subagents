#!/usr/bin/env python3
"""
Document Generator
Generates PDF and Word documents from markdown using pandoc with verbose output
"""

import subprocess
import json
from pathlib import Path
from typing import Tuple, Dict

def check_pandoc_installed():
    """Check if pandoc is installed."""
    try:
        result = subprocess.run(['pandoc', '--version'], capture_output=True, text=True)
        version_line = result.stdout.split('\n')[0]
        print(f"Using {version_line}")
        return True
    except FileNotFoundError:
        print("Error: pandoc not found. Please install pandoc.")
        return False

def generate_pdf(markdown_file: Path, output_dir: Path) -> Tuple[bool, str]:
    """
    Generate PDF from markdown file.
    
    Args:
        markdown_file: Path to markdown file
        output_dir: Directory to save PDF
        
    Returns:
        Tuple of (success, error_message)
    """
    output_file = output_dir / f"{markdown_file.stem}.pdf"
    
    # Run pandoc from the markdown_mermaid directory as required
    cmd = [
        'pandoc',
        str(markdown_file.name),
        '-o', str(output_file.absolute()),
        '--verbose',
        '--pdf-engine=xelatex',
        '--highlight-style=tango',
        '--toc',
        '--resource-path=.',
        '-V', 'geometry:margin=1in'
    ]
    
    print(f"\nGenerating PDF: {output_file.name}")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        # Change to markdown_mermaid directory for execution
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            cwd=markdown_file.parent
        )
        
        if result.returncode == 0:
            print(f"  ✓ Generated: {output_file.name}")
            return True, ""
        else:
            error_msg = result.stderr
            print(f"  ✗ Failed: {error_msg[:200]}")
            return False, error_msg
            
    except Exception as e:
        error_msg = str(e)
        print(f"  ✗ Error: {error_msg}")
        return False, error_msg

def generate_word(markdown_file: Path, output_dir: Path) -> Tuple[bool, str]:
    """
    Generate Word document from markdown file.
    
    Args:
        markdown_file: Path to markdown file
        output_dir: Directory to save Word document
        
    Returns:
        Tuple of (success, error_message)
    """
    output_file = output_dir / f"{markdown_file.stem}.docx"
    
    # Run pandoc from the markdown_mermaid directory as required
    cmd = [
        'pandoc',
        str(markdown_file.name),
        '-o', str(output_file.absolute()),
        '--verbose',
        '--toc',
        '--resource-path=.',
        '--toc-depth=3'
    ]
    
    print(f"\nGenerating Word: {output_file.name}")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        # Change to markdown_mermaid directory for execution
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            cwd=markdown_file.parent
        )
        
        if result.returncode == 0:
            print(f"  ✓ Generated: {output_file.name}")
            return True, ""
        else:
            error_msg = result.stderr
            print(f"  ✗ Failed: {error_msg[:200]}")
            return False, error_msg
            
    except Exception as e:
        error_msg = str(e)
        print(f"  ✗ Error: {error_msg}")
        return False, error_msg

def create_generation_manifest(results: Dict, manifest_dir: Path):
    """
    Create a manifest file documenting the document generation.
    
    Args:
        results: Dictionary of generation results
        manifest_dir: Directory to save manifest
    """
    manifest = {
        'pdf_generation': results.get('pdf', {}),
        'word_generation': results.get('word', {})
    }
    
    manifest_file = manifest_dir / 'document_generation_manifest.json'
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\nCreated manifest: {manifest_file.name}")

def main():
    """Main document generation function."""
    if not check_pandoc_installed():
        return
    
    # Setup paths
    markdown_dir = Path('docs/markdown_mermaid')
    pdf_dir = Path('docs/pdf')
    word_dir = Path('docs/word')
    
    # Ensure output directories exist
    pdf_dir.mkdir(parents=True, exist_ok=True)
    word_dir.mkdir(parents=True, exist_ok=True)
    
    # Process article.md
    markdown_file = markdown_dir / 'article.md'
    
    if not markdown_file.exists():
        print(f"Error: {markdown_file} not found")
        return
    
    print(f"Processing: {markdown_file}")
    print("=" * 50)
    
    results = {}
    
    # Generate PDF
    pdf_success, pdf_error = generate_pdf(markdown_file, pdf_dir)
    results['pdf'] = {
        'source': str(markdown_file),
        'success': pdf_success,
        'error': pdf_error if not pdf_success else None
    }
    
    # Generate Word
    word_success, word_error = generate_word(markdown_file, word_dir)
    results['word'] = {
        'source': str(markdown_file),
        'success': word_success,
        'error': word_error if not word_success else None
    }
    
    # Create manifest
    create_generation_manifest(results, Path('docs'))
    
    print("\n" + "=" * 50)
    print("Document generation complete:")
    print(f"  PDF: {'✓ Success' if pdf_success else '✗ Failed'}")
    print(f"  Word: {'✓ Success' if word_success else '✗ Failed'}")

if __name__ == "__main__":
    main()
