#!/usr/bin/env python3
"""
Extract Mermaid diagrams from markdown files.
Phase 1 of the enhanced Mermaid-to-PDF/Word pipeline.
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import List, Dict, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def extract_mermaid_diagrams(file_path: Path) -> List[Tuple[str, int, int]]:
    """
    Extract mermaid code blocks from a markdown file.
    
    Args:
        file_path: Path to the markdown file
        
    Returns:
        List of tuples (diagram_content, start_line, end_line)
    """
    diagrams = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        in_mermaid = False
        start_line = 0
        current_diagram = []
        
        for i, line in enumerate(lines, 1):
            if line.strip().startswith('```mermaid'):
                in_mermaid = True
                start_line = i
                current_diagram = []
            elif in_mermaid and line.strip() == '```':
                in_mermaid = False
                diagram_content = ''.join(current_diagram)
                if diagram_content.strip():
                    diagrams.append((diagram_content, start_line, i))
            elif in_mermaid:
                current_diagram.append(line)
    
    except Exception as e:
        logger.error(f"Error reading {file_path}: {e}")
    
    return diagrams


def generate_diagram_filename(base_name: str, index: int, content: str) -> str:
    """
    Generate a descriptive filename for a mermaid diagram.
    
    Args:
        base_name: Base name from the source markdown file
        index: Diagram index (1-based)
        content: Diagram content for type detection
        
    Returns:
        Generated filename
    """
    # Detect diagram type
    diagram_type = "diagram"
    if 'graph' in content[:100].lower():
        diagram_type = "graph"
    elif 'flowchart' in content[:100].lower():
        diagram_type = "flowchart"
    elif 'sequenceDiagram' in content[:100].lower():
        diagram_type = "sequence"
    elif 'classDiagram' in content[:100].lower():
        diagram_type = "class"
    elif 'stateDiagram' in content[:100].lower():
        diagram_type = "state"
    elif 'gantt' in content[:100].lower():
        diagram_type = "gantt"
    elif 'pie' in content[:100].lower():
        diagram_type = "pie"
    
    return f"{base_name}_{index:02d}_{diagram_type}.mmd"


def process_markdown_file(file_path: Path, output_dir: Path) -> Dict:
    """
    Process a single markdown file and extract its mermaid diagrams.
    
    Args:
        file_path: Path to the markdown file
        output_dir: Directory to save extracted diagrams
        
    Returns:
        Metadata about extracted diagrams
    """
    logger.info(f"Processing: {file_path}")
    
    # Extract diagrams
    diagrams = extract_mermaid_diagrams(file_path)
    
    if not diagrams:
        logger.info(f"No mermaid diagrams found in {file_path}")
        return {
            "source_file": str(file_path),
            "diagram_count": 0,
            "diagrams": []
        }
    
    # Create output directory
    mermaid_dir = output_dir / "mermaid"
    mermaid_dir.mkdir(parents=True, exist_ok=True)
    
    # Process each diagram
    base_name = file_path.stem
    diagram_metadata = []
    
    for i, (content, start_line, end_line) in enumerate(diagrams, 1):
        # Generate filename
        filename = generate_diagram_filename(base_name, i, content)
        output_path = mermaid_dir / filename
        
        # Save diagram
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"  Extracted diagram {i}: {filename}")
            
            diagram_metadata.append({
                "filename": filename,
                "start_line": start_line,
                "end_line": end_line,
                "lines": len(content.splitlines())
            })
        
        except Exception as e:
            logger.error(f"  Error saving diagram {i}: {e}")
    
    return {
        "source_file": str(file_path),
        "diagram_count": len(diagram_metadata),
        "diagrams": diagram_metadata
    }


def main():
    """Main extraction function."""
    # Setup paths
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    input_dir = base_dir / "docs" / "markdown"
    output_dir = base_dir / "docs" / "markdown_mermaid"
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Process all markdown files
    markdown_files = list(input_dir.glob("*.md"))
    
    if not markdown_files:
        logger.warning(f"No markdown files found in {input_dir}")
        return
    
    logger.info(f"Found {len(markdown_files)} markdown files to process")
    
    # Process each file and collect metadata
    all_metadata = {}
    total_diagrams = 0
    
    for md_file in markdown_files:
        metadata = process_markdown_file(md_file, output_dir)
        all_metadata[md_file.name] = metadata
        total_diagrams += metadata["diagram_count"]
    
    # Save manifest
    manifest_path = output_dir / "extraction_manifest.json"
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump({
                "total_files": len(markdown_files),
                "total_diagrams": total_diagrams,
                "files": all_metadata
            }, f, indent=2)
        
        logger.info(f"Saved extraction manifest to {manifest_path}")
    
    except Exception as e:
        logger.error(f"Error saving manifest: {e}")
    
    # Summary
    logger.info(f"\nExtraction complete:")
    logger.info(f"  Files processed: {len(markdown_files)}")
    logger.info(f"  Total diagrams extracted: {total_diagrams}")
    logger.info(f"  Output directory: {output_dir}")


if __name__ == "__main__":
    main()