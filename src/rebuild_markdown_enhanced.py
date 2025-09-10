#!/usr/bin/env python3
"""
Rebuild markdown files with image references and scaling attributes.
Phase 3 of the enhanced Mermaid-to-PDF/Word pipeline.
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_image_dimensions(image_path: Path) -> Optional[Tuple[int, int]]:
    """
    Get dimensions of an image file using PIL if available, otherwise skip.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Tuple of (width, height) or None if cannot determine
    """
    try:
        from PIL import Image
        with Image.open(image_path) as img:
            return img.size
    except ImportError:
        logger.debug("PIL not available, using default scaling")
        return None
    except Exception as e:
        logger.warning(f"Could not get dimensions for {image_path}: {e}")
        return None


def determine_scaling(width: Optional[int], height: Optional[int]) -> str:
    """
    Determine appropriate scaling attribute based on image dimensions.
    
    Args:
        width: Image width in pixels
        height: Image height in pixels
        
    Returns:
        Scaling attribute string
    """
    if width is None or height is None:
        # Default scaling when dimensions unknown
        return "{width=70%}"
    
    # Apply scaling rules
    if height > 700:
        return "{height=60%}"
    elif height > 600:
        return "{height=70%}"
    elif width > 600:
        return "{width=70%}"
    else:
        return "{width=70%}"


def rebuild_markdown_file(
    source_path: Path,
    output_path: Path,
    images_dir: Path,
    diagram_mapping: Dict
) -> Dict:
    """
    Rebuild a markdown file replacing mermaid blocks with image references.
    
    Args:
        source_path: Path to the source markdown file
        output_path: Path to save the rebuilt markdown
        images_dir: Directory containing generated images
        diagram_mapping: Mapping of diagrams to image files
        
    Returns:
        Dictionary with rebuild results
    """
    logger.info(f"Rebuilding: {source_path.name}")
    
    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.splitlines(keepends=True)
        
        # Track replacements
        replacements = []
        diagram_index = 0
        output_lines = []
        in_mermaid = False
        mermaid_start = 0
        
        for i, line in enumerate(lines):
            if line.strip().startswith('```mermaid'):
                in_mermaid = True
                mermaid_start = i
            elif in_mermaid and line.strip() == '```':
                in_mermaid = False
                
                # Find corresponding image
                source_name = source_path.stem
                if source_name in diagram_mapping and diagram_index < len(diagram_mapping[source_name]):
                    diagram_info = diagram_mapping[source_name][diagram_index]
                    mmd_file = diagram_info["filename"]
                    png_file = mmd_file.replace('.mmd', '.png')
                    png_path = images_dir / png_file
                    
                    if png_path.exists():
                        # Get image dimensions and determine scaling
                        dimensions = get_image_dimensions(png_path)
                        if dimensions:
                            width, height = dimensions
                            scaling = determine_scaling(width, height)
                            logger.info(f"  Image {png_file}: {width}x{height} → {scaling}")
                        else:
                            scaling = determine_scaling(None, None)
                            logger.info(f"  Image {png_file}: using default scaling {scaling}")
                        
                        # Create image reference with scaling
                        image_ref = f"![Diagram {diagram_index + 1}](images/{png_file}){scaling}\n"
                        output_lines.append(image_ref)
                        
                        replacements.append({
                            "diagram_index": diagram_index + 1,
                            "image_file": png_file,
                            "scaling": scaling,
                            "line_range": f"{mermaid_start + 1}-{i + 1}"
                        })
                    else:
                        logger.warning(f"  Image not found: {png_file}")
                        # Keep original mermaid block
                        output_lines.extend(lines[mermaid_start:i+1])
                else:
                    logger.warning(f"  No mapping for diagram {diagram_index + 1}")
                    # Keep original mermaid block
                    output_lines.extend(lines[mermaid_start:i+1])
                
                diagram_index += 1
            elif not in_mermaid:
                output_lines.append(line)
        
        # Write rebuilt markdown
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.writelines(output_lines)
        
        logger.info(f"  Replaced {len(replacements)} mermaid blocks")
        
        return {
            "source_file": source_path.name,
            "output_file": output_path.name,
            "replacements": len(replacements),
            "details": replacements
        }
    
    except Exception as e:
        logger.error(f"Error rebuilding {source_path}: {e}")
        return {
            "source_file": source_path.name,
            "error": str(e)
        }


def main():
    """Main markdown rebuilding function."""
    # Setup paths
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    source_dir = base_dir / "docs" / "markdown"
    output_dir = base_dir / "docs" / "markdown_mermaid"
    images_dir = output_dir / "images"
    extraction_manifest = output_dir / "extraction_manifest.json"
    
    # Load extraction manifest
    if not extraction_manifest.exists():
        logger.error(f"Extraction manifest not found at {extraction_manifest}")
        return
    
    try:
        with open(extraction_manifest, 'r', encoding='utf-8') as f:
            extraction_data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading extraction manifest: {e}")
        return
    
    # Build diagram mapping
    diagram_mapping = {}
    for filename, file_data in extraction_data["files"].items():
        source_name = Path(filename).stem
        if file_data["diagram_count"] > 0:
            diagram_mapping[source_name] = file_data["diagrams"]
    
    # Process markdown files
    markdown_files = list(source_dir.glob("*.md"))
    
    if not markdown_files:
        logger.warning(f"No markdown files found in {source_dir}")
        return
    
    logger.info(f"Found {len(markdown_files)} markdown files to rebuild")
    
    # Rebuild each file
    rebuild_results = []
    success_count = 0
    
    for md_file in sorted(markdown_files):
        output_path = output_dir / md_file.name
        result = rebuild_markdown_file(md_file, output_path, images_dir, diagram_mapping)
        rebuild_results.append(result)
        
        if "error" not in result:
            success_count += 1
    
    # Save rebuild manifest
    rebuild_manifest = {
        "total_files": len(markdown_files),
        "successful": success_count,
        "failed": len(markdown_files) - success_count,
        "results": rebuild_results
    }
    
    manifest_path = output_dir / "rebuild_manifest.json"
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(rebuild_manifest, f, indent=2)
        logger.info(f"Saved rebuild manifest to {manifest_path}")
    except Exception as e:
        logger.error(f"Error saving rebuild manifest: {e}")
    
    # Summary
    logger.info(f"\nMarkdown rebuild complete:")
    logger.info(f"  Files processed: {len(markdown_files)}")
    logger.info(f"  Successful: {success_count}")
    logger.info(f"  Failed: {len(markdown_files) - success_count}")
    logger.info(f"  Output directory: {output_dir}")


if __name__ == "__main__":
    main()