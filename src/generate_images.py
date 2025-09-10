#!/usr/bin/env python3
"""
Generate PNG images from Mermaid diagram files.
Phase 2 of the enhanced Mermaid-to-PDF/Word pipeline.
Uses -H parameter for height specification.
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


def check_mmdc_installation() -> bool:
    """Check if mermaid CLI (mmdc) is installed."""
    try:
        result = subprocess.run(['mmdc', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            logger.info(f"Mermaid CLI version: {result.stdout.strip()}")
            return True
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
    
    logger.error("Mermaid CLI (mmdc) not found. Please install with: npm install -g @mermaid-js/mermaid-cli")
    return False


def generate_image(mmd_file: Path, output_dir: Path, height: int = 800) -> Dict:
    """
    Generate a PNG image from a mermaid diagram file.
    
    Args:
        mmd_file: Path to the .mmd file
        output_dir: Directory to save the generated image
        height: Height parameter for mmdc (-H flag)
        
    Returns:
        Dictionary with generation results
    """
    # Prepare output path
    png_filename = mmd_file.stem + ".png"
    png_path = output_dir / png_filename
    
    # Prepare mmdc command with -H parameter
    cmd = [
        'mmdc',
        '-i', str(mmd_file),
        '-o', str(png_path),
        '-H', str(height),  # Using -H for height parameter
        '--theme', 'default',
        '--backgroundColor', 'white'
    ]
    
    try:
        logger.info(f"  Generating: {png_filename}")
        logger.debug(f"  Command: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0 and png_path.exists():
            file_size = png_path.stat().st_size
            logger.info(f"    ✓ Generated successfully ({file_size:,} bytes)")
            return {
                "status": "success",
                "mmd_file": mmd_file.name,
                "png_file": png_filename,
                "size_bytes": file_size,
                "height_param": height
            }
        else:
            logger.error(f"    ✗ Generation failed")
            if result.stderr:
                logger.error(f"    Error: {result.stderr}")
            return {
                "status": "failed",
                "mmd_file": mmd_file.name,
                "error": result.stderr or "Unknown error"
            }
    
    except subprocess.TimeoutExpired:
        logger.error(f"    ✗ Generation timed out")
        return {
            "status": "timeout",
            "mmd_file": mmd_file.name,
            "error": "Generation timed out after 30 seconds"
        }
    
    except Exception as e:
        logger.error(f"    ✗ Exception: {e}")
        return {
            "status": "error",
            "mmd_file": mmd_file.name,
            "error": str(e)
        }


def determine_height(mmd_file: Path) -> int:
    """
    Determine optimal height based on diagram content.
    
    Args:
        mmd_file: Path to the mermaid file
        
    Returns:
        Height value for -H parameter
    """
    try:
        with open(mmd_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Count lines and nodes to estimate complexity
        lines = content.splitlines()
        line_count = len(lines)
        
        # Check for specific diagram types that tend to be tall
        if 'sequenceDiagram' in content:
            return 1200  # Sequence diagrams often need more height
        elif 'gantt' in content:
            return 600   # Gantt charts are usually horizontal
        elif line_count > 100:
            return 1000  # Complex diagrams
        elif line_count > 50:
            return 800   # Medium diagrams
        else:
            return 600   # Simple diagrams
    
    except Exception as e:
        logger.warning(f"Could not analyze {mmd_file}: {e}")
        return 800  # Default height


def main():
    """Main image generation function."""
    # Check mmdc installation
    if not check_mmdc_installation():
        return
    
    # Setup paths
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    mermaid_dir = base_dir / "docs" / "markdown_mermaid" / "mermaid"
    images_dir = base_dir / "docs" / "markdown_mermaid" / "images"
    manifest_path = base_dir / "docs" / "markdown_mermaid" / "extraction_manifest.json"
    
    # Create images directory
    images_dir.mkdir(parents=True, exist_ok=True)
    
    # Load extraction manifest
    if not manifest_path.exists():
        logger.error(f"Extraction manifest not found at {manifest_path}")
        logger.error("Please run Phase 1 (extract_mermaid.py) first")
        return
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            extraction_data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading manifest: {e}")
        return
    
    # Get all .mmd files
    mmd_files = list(mermaid_dir.glob("*.mmd"))
    
    if not mmd_files:
        logger.warning(f"No .mmd files found in {mermaid_dir}")
        return
    
    logger.info(f"Found {len(mmd_files)} mermaid files to process")
    
    # Process each file
    generation_results = []
    success_count = 0
    failed_count = 0
    
    for mmd_file in sorted(mmd_files):
        # Determine optimal height for this diagram
        height = determine_height(mmd_file)
        
        # Generate image with -H parameter
        result = generate_image(mmd_file, images_dir, height)
        generation_results.append(result)
        
        if result["status"] == "success":
            success_count += 1
        else:
            failed_count += 1
    
    # Save generation manifest
    generation_manifest = {
        "total_files": len(mmd_files),
        "successful": success_count,
        "failed": failed_count,
        "results": generation_results
    }
    
    manifest_output = base_dir / "docs" / "markdown_mermaid" / "generation_manifest.json"
    try:
        with open(manifest_output, 'w', encoding='utf-8') as f:
            json.dump(generation_manifest, f, indent=2)
        logger.info(f"Saved generation manifest to {manifest_output}")
    except Exception as e:
        logger.error(f"Error saving generation manifest: {e}")
    
    # Summary
    logger.info(f"\nImage generation complete:")
    logger.info(f"  Total processed: {len(mmd_files)}")
    logger.info(f"  Successful: {success_count}")
    logger.info(f"  Failed: {failed_count}")
    logger.info(f"  Output directory: {images_dir}")
    
    if failed_count > 0:
        logger.warning(f"  ⚠ {failed_count} files failed to generate")
        logger.warning("  Check generation_manifest.json for details")


if __name__ == "__main__":
    main()