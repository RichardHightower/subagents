#!/usr/bin/env python3
"""
Mermaid Image Generator
Converts .mmd files to PNG images using mmdc CLI with height parameter
"""

import subprocess
import json
from pathlib import Path
from typing import List, Dict

def check_mmdc_installed():
    """Check if mmdc is installed."""
    try:
        result = subprocess.run(['mmdc', '--version'], capture_output=True, text=True)
        print(f"Using mmdc version: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("Error: mmdc (Mermaid CLI) not found. Please install with: npm install -g @mermaid-js/mermaid-cli")
        return False

def generate_image(mmd_file: Path, output_dir: Path, height: int = 800) -> bool:
    """
    Generate PNG image from .mmd file using mmdc with -H parameter.
    
    Args:
        mmd_file: Path to .mmd file
        output_dir: Directory to save PNG file
        height: Height parameter for mmdc
        
    Returns:
        True if successful, False otherwise
    """
    output_file = output_dir / f"{mmd_file.stem}.png"
    
    # Use -H for height parameter as specified
    cmd = [
        'mmdc',
        '-i', str(mmd_file),
        '-o', str(output_file),
        '-H', str(height),
        '--theme', 'default',
        '--backgroundColor', 'white'
    ]
    
    try:
        print(f"Generating: {output_file.name} (height={height}px)")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"  ✓ Generated: {output_file.name}")
            return True
        else:
            print(f"  ✗ Failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Error generating {output_file.name}: {e}")
        return False

def create_generation_manifest(mmd_files: List[Path], success_count: int, manifest_dir: Path):
    """
    Create a manifest file documenting the image generation.
    
    Args:
        mmd_files: List of processed .mmd files
        success_count: Number of successfully generated images
        manifest_dir: Directory to save manifest
    """
    manifest = {
        'total_files': len(mmd_files),
        'successful_generations': success_count,
        'failed_generations': len(mmd_files) - success_count,
        'processed_files': [str(f) for f in mmd_files]
    }
    
    manifest_file = manifest_dir / 'image_generation_manifest.json'
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\nCreated manifest: {manifest_file.name}")

def main():
    """Main image generation function."""
    if not check_mmdc_installed():
        return
    
    # Setup paths
    mermaid_dir = Path('docs/markdown_mermaid/mermaid')
    images_dir = Path('docs/markdown_mermaid/images')
    
    # Ensure output directory exists
    images_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all .mmd files
    mmd_files = list(mermaid_dir.glob('*.mmd'))
    
    if not mmd_files:
        print("No .mmd files found to process")
        return
    
    print(f"\nProcessing {len(mmd_files)} mermaid files...")
    print("=" * 50)
    
    success_count = 0
    for mmd_file in mmd_files:
        # Determine height based on diagram type
        height = 800  # Default height
        if 'flowchart' in mmd_file.stem:
            height = 1000
        elif 'class' in mmd_file.stem:
            height = 1200
        
        if generate_image(mmd_file, images_dir, height):
            success_count += 1
    
    # Create manifest
    create_generation_manifest(mmd_files, success_count, images_dir)
    
    print(f"\nImage generation complete: {success_count}/{len(mmd_files)} images generated")

if __name__ == "__main__":
    main()
