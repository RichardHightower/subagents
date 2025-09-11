#!/usr/bin/env python3
"""
Markdown Rebuilder with Image Scaling
Replaces mermaid code blocks with scaled image links
"""

import re
import json
from pathlib import Path
from PIL import Image
from typing import Tuple, List, Dict

def get_image_dimensions(image_path: Path) -> Tuple[int, int]:
    """Get image dimensions (width, height)."""
    try:
        with Image.open(image_path) as img:
            return img.size
    except Exception as e:
        print(f"Warning: Could not read dimensions for {image_path}: {e}")
        return (0, 0)

def determine_scaling(width: int, height: int) -> str:
    """
    Determine appropriate scaling attribute based on image dimensions.
    
    Args:
        width: Image width in pixels
        height: Image height in pixels
        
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

def rebuild_markdown_with_images(markdown_file: Path, images_dir: Path, output_file: Path) -> int:
    """
    Replace mermaid code blocks with scaled image links.
    
    Args:
        markdown_file: Original markdown file
        images_dir: Directory containing generated images
        output_file: Output markdown file path
        
    Returns:
        Number of replacements made
    """
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match mermaid code blocks
    pattern = r'```mermaid\n(.*?)\n```'
    
    replacement_count = 0
    diagram_index = 1
    
    def replace_with_image(match):
        nonlocal replacement_count, diagram_index
        
        # Determine diagram type from content
        diagram_content = match.group(1)
        diagram_type = 'diagram'
        
        if 'flowchart' in diagram_content.lower():
            diagram_type = 'flowchart'
        elif 'mindmap' in diagram_content.lower():
            diagram_type = 'mindmap'
        elif 'classDiagram' in diagram_content.lower():
            diagram_type = 'class'
        elif 'graph' in diagram_content.lower():
            diagram_type = 'graph'
        
        # Construct image filename
        source_name = markdown_file.stem
        image_filename = f"{source_name}_{diagram_index:02d}_{diagram_type}.png"
        image_path = images_dir / image_filename
        
        # Get image dimensions and determine scaling
        width, height = get_image_dimensions(image_path)
        scaling = determine_scaling(width, height)
        
        # Create image link with scaling
        alt_text = f"{diagram_type.capitalize()} diagram {diagram_index}"
        image_link = f"![{alt_text}](images/{image_filename}){scaling}"
        
        print(f"  Replacing diagram {diagram_index} with {image_filename} ({width}x{height}) {scaling}")
        
        diagram_index += 1
        replacement_count += 1
        
        return image_link
    
    # Replace all mermaid blocks with image links
    new_content = re.sub(pattern, replace_with_image, content, flags=re.DOTALL)
    
    # Save the rebuilt markdown
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    return replacement_count

def create_rebuild_manifest(processed_files: List[Dict], manifest_dir: Path):
    """
    Create a manifest file documenting the rebuild process.
    
    Args:
        processed_files: List of processed file information
        manifest_dir: Directory to save manifest
    """
    manifest = {
        'total_files_processed': len(processed_files),
        'files': processed_files
    }
    
    manifest_file = manifest_dir / 'rebuild_manifest.json'
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\nCreated manifest: {manifest_file.name}")

def main():
    """Main rebuild function."""
    # Setup paths
    markdown_dir = Path('docs/markdown')
    images_dir = Path('docs/markdown_mermaid/images')
    output_dir = Path('docs/markdown_mermaid')
    
    # Process article.md
    markdown_file = markdown_dir / 'article.md'
    output_file = output_dir / 'article.md'
    
    if not markdown_file.exists():
        print(f"Error: {markdown_file} not found")
        return
    
    print(f"Rebuilding: {markdown_file}")
    
    # Rebuild markdown with images
    replacement_count = rebuild_markdown_with_images(markdown_file, images_dir, output_file)
    
    print(f"  Replaced {replacement_count} mermaid blocks with scaled images")
    print(f"  Saved to: {output_file}")
    
    # Create manifest
    processed_files = [{
        'source': str(markdown_file),
        'output': str(output_file),
        'replacements': replacement_count
    }]
    
    create_rebuild_manifest(processed_files, output_dir)
    
    print(f"\nRebuild complete: {output_file}")

if __name__ == "__main__":
    main()
