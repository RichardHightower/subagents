#!/usr/bin/env python3
"""
Flexible Mermaid Diagram Extractor
Extracts mermaid code blocks from any markdown file
"""

import re
import os
import sys
import json
from pathlib import Path
from typing import List, Dict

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

def save_mermaid_files(diagrams: List[Dict], output_dir: Path, base_name: str) -> List[Path]:
    """
    Save extracted diagrams to .mmd files.
    
    Args:
        diagrams: List of diagram dictionaries
        output_dir: Directory to save files
        base_name: Base name for output files
        
    Returns:
        List of saved file paths
    """
    saved_files = []
    
    for diagram in diagrams:
        # Create filename with index and type
        filename = f"{base_name}_{diagram['index']:02d}_{diagram['type']}.mmd"
        filepath = output_dir / filename
        
        # Write diagram content
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(diagram['content'])
        
        saved_files.append(filepath)
        print(f"Extracted: {filename}")
    
    return saved_files

def create_extraction_manifest(source_file: Path, extracted_files: List[Path], output_dir: Path, base_name: str):
    """
    Create a manifest file documenting the extraction.
    
    Args:
        source_file: Original markdown file
        extracted_files: List of extracted .mmd files
        output_dir: Directory containing extracted files
        base_name: Base name for manifest
    """
    manifest = {
        'source_file': str(source_file),
        'extraction_timestamp': os.path.getmtime(source_file),
        'extracted_files': [str(f.name) for f in extracted_files],
        'total_diagrams': len(extracted_files)
    }
    
    manifest_file = output_dir / f"{base_name}_extraction_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"Created manifest: {manifest_file.name}")

def main():
    """Main extraction function."""
    if len(sys.argv) != 2:
        print("Usage: python extract_mermaid_flexible.py <markdown_file>")
        sys.exit(1)
    
    # Get input file
    markdown_file = Path(sys.argv[1])
    
    if not markdown_file.exists():
        print(f"Error: {markdown_file} not found")
        sys.exit(1)
    
    # Setup output directory
    mermaid_dir = Path('docs/markdown_mermaid/mermaid')
    mermaid_dir.mkdir(parents=True, exist_ok=True)
    
    # Get base name from input file
    base_name = markdown_file.stem
    
    print(f"Processing: {markdown_file}")
    
    # Extract diagrams
    diagrams = extract_mermaid_diagrams(markdown_file)
    print(f"Found {len(diagrams)} mermaid diagrams")
    
    if diagrams:
        # Save diagrams
        saved_files = save_mermaid_files(diagrams, mermaid_dir, base_name)
        
        # Create manifest
        create_extraction_manifest(markdown_file, saved_files, mermaid_dir, base_name)
        
        print(f"\nExtraction complete: {len(saved_files)} diagrams saved to {mermaid_dir}")
    else:
        print("No mermaid diagrams found")

if __name__ == "__main__":
    main()