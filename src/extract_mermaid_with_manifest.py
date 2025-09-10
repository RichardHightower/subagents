#!/usr/bin/env python3
"""
Extract Mermaid diagrams from markdown files and create a manifest.
"""
import re
import json
import logging
from pathlib import Path
from typing import List, Dict, Tuple
from datetime import datetime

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

def extract_mermaid_diagrams(content: str, source_name: str) -> Tuple[List[Dict], str]:
    """
    Extract Mermaid diagrams from markdown content and replace with placeholders.
    
    Returns:
        Tuple of (list of diagram info, modified content)
    """
    pattern = r'```mermaid\n(.*?)\n```'
    diagrams = []
    counter = 1
    
    def replace_diagram(match):
        nonlocal counter
        diagram_content = match.group(1)
        
        # Generate filename
        filename = f"{source_name}_{counter:02d}_diagram.mmd"
        image_name = f"{source_name}_{counter:02d}_diagram.png"
        
        diagram_info = {
            'index': counter,
            'mermaid_file': filename,
            'image_file': image_name,
            'content': diagram_content,
            'line_count': len(diagram_content.split('\n'))
        }
        diagrams.append(diagram_info)
        
        # Create placeholder for image
        placeholder = f"![Diagram {counter}]({image_name})"
        counter += 1
        return placeholder
    
    # Replace all mermaid blocks with placeholders
    modified_content = re.sub(pattern, replace_diagram, content, flags=re.DOTALL)
    
    return diagrams, modified_content

def save_diagrams(diagrams: List[Dict], output_dir: Path, logger: logging.Logger):
    """Save extracted diagrams to files."""
    for diagram in diagrams:
        mermaid_file = output_dir / diagram['mermaid_file']
        with open(mermaid_file, 'w', encoding='utf-8') as f:
            f.write(diagram['content'])
        logger.info(f"Saved diagram to {mermaid_file}")

def create_manifest(diagrams: List[Dict], source_file: str, output_dir: Path) -> Dict:
    """Create a manifest for the extraction process."""
    manifest = {
        'timestamp': datetime.now().isoformat(),
        'source_file': source_file,
        'total_diagrams': len(diagrams),
        'output_directory': str(output_dir),
        'diagrams': []
    }
    
    for diagram in diagrams:
        manifest['diagrams'].append({
            'index': diagram['index'],
            'mermaid_file': diagram['mermaid_file'],
            'image_file': diagram['image_file'],
            'line_count': diagram['line_count'],
            'status': 'extracted'
        })
    
    return manifest

def main():
    """Main extraction process."""
    # Setup paths
    input_file = Path('docs/markdown/test-diagrams.md')
    output_dir = Path('docs/markdown_mermaid')
    log_dir = Path('logs')
    
    # Create directories
    output_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Setup logging
    log_file = log_dir / f"extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = setup_logging(log_file)
    
    logger.info("=" * 60)
    logger.info("PHASE 2: MERMAID EXTRACTION")
    logger.info("=" * 60)
    logger.info(f"Processing: {input_file}")
    
    # Read input file
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    logger.info(f"Read {len(content)} characters from {input_file}")
    
    # Extract diagrams
    source_name = input_file.stem
    diagrams, modified_content = extract_mermaid_diagrams(content, source_name)
    logger.info(f"Extracted {len(diagrams)} diagrams")
    
    # Save diagrams
    save_diagrams(diagrams, output_dir, logger)
    
    # Save modified markdown
    output_md = output_dir / f"{source_name}.md"
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write(modified_content)
    logger.info(f"Saved modified markdown to {output_md}")
    
    # Create and save manifest
    manifest = create_manifest(diagrams, str(input_file), output_dir)
    manifest_file = output_dir / f"{source_name}_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    logger.info(f"Created manifest: {manifest_file}")
    
    # Summary
    logger.info("=" * 60)
    logger.info("EXTRACTION SUMMARY")
    logger.info(f"Total diagrams extracted: {len(diagrams)}")
    logger.info(f"Output directory: {output_dir}")
    logger.info(f"Manifest file: {manifest_file}")
    logger.info("=" * 60)
    
    return manifest

if __name__ == "__main__":
    manifest = main()
    print(json.dumps(manifest, indent=2))