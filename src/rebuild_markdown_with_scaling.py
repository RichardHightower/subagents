#!/usr/bin/env python3
"""
Rebuild markdown with proper image scaling attributes.
"""
import re
import logging
from pathlib import Path
from datetime import datetime
from PIL import Image
from typing import Tuple, Dict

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

def get_image_dimensions(image_path: Path) -> Tuple[int, int]:
    """Get image dimensions (width, height)."""
    try:
        with Image.open(image_path) as img:
            return img.width, img.height
    except Exception as e:
        print(f"Error reading image {image_path}: {e}")
        return 800, 600  # Default dimensions

def determine_scaling(width: int, height: int) -> str:
    """
    Determine appropriate scaling based on image dimensions.
    
    Rules:
    - Very tall (height > 700px): {height=60%}
    - Tall (height > 600px): {height=70%}
    - Wide (width > 600px): {width=70%}
    - Default: {width=70%}
    """
    if height > 700:
        return "{height=60%}"
    elif height > 600:
        return "{height=70%}"
    elif width > 600:
        return "{width=70%}"
    else:
        return "{width=70%}"

def apply_scaling_to_markdown(content: str, work_dir: Path, logger: logging.Logger) -> Tuple[str, Dict]:
    """Apply scaling attributes to all image references."""
    pattern = r'!\[([^\]]*)\]\(([^\)]+\.png)\)'
    scaling_stats = {
        'total_images': 0,
        'scaled_images': [],
        'scaling_applied': []
    }
    
    def replace_image(match):
        alt_text = match.group(1)
        image_name = match.group(2)
        image_path = work_dir / image_name
        
        scaling_stats['total_images'] += 1
        
        # Get image dimensions
        width, height = get_image_dimensions(image_path)
        
        # Determine scaling
        scaling = determine_scaling(width, height)
        
        # Log scaling decision
        logger.info(f"Image: {image_name} - Dimensions: {width}x{height} - Scaling: {scaling}")
        scaling_stats['scaled_images'].append(image_name)
        scaling_stats['scaling_applied'].append({
            'image': image_name,
            'width': width,
            'height': height,
            'scaling': scaling
        })
        
        # Return image with scaling
        return f"![{alt_text}]({image_name}){scaling}"
    
    # Apply scaling to all images
    scaled_content = re.sub(pattern, replace_image, content)
    
    return scaled_content, scaling_stats

def main():
    """Main rebuild process."""
    # Setup paths
    work_dir = Path('docs/markdown_mermaid')
    log_dir = Path('logs')
    
    # Setup logging
    log_file = log_dir / f"markdown_rebuild_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = setup_logging(log_file)
    
    logger.info("=" * 60)
    logger.info("PHASE 4: MARKDOWN REBUILD WITH SCALING")
    logger.info("=" * 60)
    
    # Read the markdown file
    input_file = work_dir / 'test-diagrams.md'
    logger.info(f"Reading: {input_file}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    logger.info(f"Read {len(content)} characters")
    
    # Apply scaling
    scaled_content, stats = apply_scaling_to_markdown(content, work_dir, logger)
    
    # Save the scaled version (overwrite the original)
    with open(input_file, 'w', encoding='utf-8') as f:
        f.write(scaled_content)
    
    logger.info(f"Saved scaled markdown to: {input_file}")
    
    # Summary
    logger.info("=" * 60)
    logger.info("SCALING SUMMARY")
    logger.info(f"Total images processed: {stats['total_images']}")
    logger.info("Scaling applied:")
    for item in stats['scaling_applied']:
        logger.info(f"  - {item['image']}: {item['scaling']} ({item['width']}x{item['height']})")
    logger.info(f"Output file: {input_file}")
    logger.info("=" * 60)
    
    return stats

if __name__ == "__main__":
    import json
    stats = main()
    print(json.dumps(stats, indent=2))