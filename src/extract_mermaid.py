#!/usr/bin/env python3
"""
Mermaid Diagram Extractor
Extracts mermaid code blocks from markdown files and saves them as .mmd files
"""

import re
import os
import json
from pathlib import Path
from typing import List, Dict, Tuple

def extract_mermaid_diagrams(markdown_file: Path) -> List[Dict]:
    """
    Extract all mermaid code blocks from a markdown file.
    
    Args:
        markdown_file: Path to markdown file
        
    Returns:
        List of dictionaries containing diagram content and metadata
    """
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match mermaid code blocks
    pattern = r'```mermaid\n(.*?)\n```'
    matches = re.findall(pattern, content, re.DOTALL)
    
    diagrams = []
    for idx, diagram_content in enumerate(matches, 1):
        # Try to identify diagram type from content
        diagram_type = 'diagram'
        if 'flowchart' in diagram_content.lower():
            diagram_type = 'flowchart'
        elif 'mindmap' in diagram_content.lower():
            diagram_type = 'mindmap'
        elif 'classDiagram' in diagram_content.lower():
            diagram_type = 'class'
        elif 'sequenceDiagram' in diagram_content.lower():
            diagram_type = 'sequence'
        elif 'graph' in diagram_content.lower():
            diagram_type = 'graph'
        
        diagrams.append({
            'content': diagram_content,
            'type': diagram_type,
            'index': idx,
            'source_file': markdown_file.name
        })
    
    return diagrams

def save_mermaid_files(diagrams: List[Dict], output_dir: Path) -> List[Path]:
    """
    Save extracted diagrams as .mmd files.
    
    Args:
        diagrams: List of diagram dictionaries
        output_dir: Directory to save .mmd files
        
    Returns:
        List of paths to saved .mmd files
    """
    saved_files = []
    
    for diagram in diagrams:
        # Create filename
        source_name = Path(diagram['source_file']).stem
        filename = f"{source_name}_{diagram['index']:02d}_{diagram['type']}.mmd"
        filepath = output_dir / filename
        
        # Save diagram content
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(diagram['content'])
        
        saved_files.append(filepath)
        print(f"Extracted: {filename}")
    
    return saved_files

def create_extraction_manifest(source_file: Path, extracted_files: List[Path], manifest_dir: Path):
    """
    Create a manifest file documenting the extraction.
    
    Args:
        source_file: Original markdown file
        extracted_files: List of extracted .mmd files
        manifest_dir: Directory to save manifest
    """
    manifest = {
        'source_file': str(source_file),
        'extraction_timestamp': os.path.getmtime(source_file),
        'total_diagrams': len(extracted_files),
        'extracted_files': [str(f) for f in extracted_files]
    }
    
    manifest_file = manifest_dir / f"{source_file.stem}_extraction_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"Created manifest: {manifest_file.name}")

def main():
    """Main extraction function."""
    # Setup paths
    markdown_dir = Path('docs/markdown')
    mermaid_dir = Path('docs/markdown_mermaid/mermaid')
    
    # Ensure output directory exists
    mermaid_dir.mkdir(parents=True, exist_ok=True)
    
    # Process the article
    markdown_file = markdown_dir / 'article.md'
    
    if not markdown_file.exists():
        print(f"Error: {markdown_file} not found")
        return
    
    print(f"Processing: {markdown_file}")
    
    # Extract diagrams
    diagrams = extract_mermaid_diagrams(markdown_file)
    print(f"Found {len(diagrams)} mermaid diagrams")
    
    if diagrams:
        # Save diagrams
        saved_files = save_mermaid_files(diagrams, mermaid_dir)
        
        # Create manifest
        create_extraction_manifest(markdown_file, saved_files, mermaid_dir)
        
        print(f"\nExtraction complete: {len(saved_files)} diagrams saved to {mermaid_dir}")
    else:
        print("No mermaid diagrams found")

if __name__ == "__main__":
    main()
