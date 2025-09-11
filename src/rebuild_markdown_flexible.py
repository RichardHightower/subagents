#!/usr/bin/env python3
"""
Flexible Markdown Rebuilder with Scaling
Replaces mermaid blocks with scaled PNG images
"""

import re
import os
import sys
import json
from pathlib import Path
from PIL import Image
from typing import Tuple, Optional

def get_image_dimensions(image_path: Path) -> Optional[Tuple[int, int]]:
    """
    Get dimensions of an image file.
    
    Args:
        image_path: Path to image file
        
    Returns:
        Tuple of (width, height) or None if error
    """
    try:
        with Image.open(image_path) as img:
            return img.size
    except Exception as e:
        print(f"  Warning: Could not read {image_path}: {e}")
        return None

def determine_scaling(width: int, height: int) -> str:
    """
    Determine appropriate scaling based on image dimensions.
    
    Args:
        width: Image width
        height: Image height
        
    Returns:
        Scaling attribute string
    """
    if height > 700:
        return "{height=60%}"
    elif height > 600:
        return "{height=70%}"
    elif width > 600:
        return "{width=70%}"
    else:
        return "{width=70%}"

def rebuild_markdown_with_scaling(markdown_file: Path, output_file: Path, image_dir: Path) -> int:
    """
    Replace mermaid blocks with scaled image references.
    
    Args:
        markdown_file: Source markdown file
        output_file: Output markdown file
        image_dir: Directory containing PNG images
        
    Returns:
        Number of replacements made
    """
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Get base name from input file
    base_name = markdown_file.stem
    
    # Pattern to match mermaid code blocks
    pattern = r'```mermaid\n.*?\n```'
    
    # Find all mermaid blocks
    mermaid_blocks = re.findall(pattern, content, re.DOTALL)
    replacement_count = 0
    
    # Replace each mermaid block
    for idx, block in enumerate(mermaid_blocks, 1):
        # Construct image filename
        # Try to find matching image file
        image_patterns = [
            f"{base_name}_{idx:02d}_*.png",
            f"{base_name}_{idx:01d}_*.png"
        ]
        
        image_file = None
        for pattern_str in image_patterns:
            matching_files = list(image_dir.glob(pattern_str))
            if matching_files:
                image_file = matching_files[0]
                break
        
        if not image_file:
            print(f"  Warning: No image found for diagram {idx}")
            continue
        
        # Get image dimensions
        dimensions = get_image_dimensions(image_file)
        if dimensions:
            width, height = dimensions
            scaling = determine_scaling(width, height)
            
            # Create image reference with scaling
            image_ref = f"![{base_name}_diagram_{idx}](mermaid/{image_file.name}){scaling}"
            
            # Replace the mermaid block
            content = content.replace(block, image_ref, 1)
            replacement_count += 1
            
            print(f"  Replacing diagram {idx} with {image_file.name} ({width}x{height}) {scaling}")
        else:
            print(f"  Skipping diagram {idx} - could not read image")
    
    # Save the rebuilt markdown
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  Replaced {replacement_count} mermaid blocks with scaled images")
    print(f"  Saved to: {output_file}")
    
    return replacement_count

def create_rebuild_manifest(source_file: Path, output_file: Path, replacements: int):
    """
    Create a manifest documenting the rebuild process.
    
    Args:
        source_file: Original markdown file
        output_file: Rebuilt markdown file
        replacements: Number of replacements made
    """
    manifest = {
        'source_file': str(source_file),
        'output_file': str(output_file),
        'rebuild_timestamp': os.path.getmtime(output_file),
        'replacements_made': replacements,
        'scaling_applied': True
    }
    
    manifest_file = output_file.parent / f"{output_file.stem}_rebuild_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\nCreated manifest: {manifest_file.name}")

def main():
    """Main rebuild function."""
    if len(sys.argv) != 3:
        print("Usage: python rebuild_markdown_flexible.py <input_markdown> <output_markdown>")
        sys.exit(1)
    
    # Get paths
    markdown_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])
    image_dir = Path('docs/markdown_mermaid/mermaid')
    
    if not markdown_file.exists():
        print(f"Error: {markdown_file} not found")
        sys.exit(1)
    
    if not image_dir.exists():
        print(f"Error: Image directory {image_dir} not found")
        sys.exit(1)
    
    print(f"Rebuilding: {markdown_file}")
    
    # Rebuild markdown with scaling
    replacements = rebuild_markdown_with_scaling(markdown_file, output_file, image_dir)
    
    if replacements > 0:
        # Create manifest
        create_rebuild_manifest(markdown_file, output_file, replacements)
        
        print(f"\nRebuild complete: {output_file}")
    else:
        print("\nNo mermaid blocks were replaced")

if __name__ == "__main__":
    main()