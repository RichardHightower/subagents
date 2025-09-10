#!/usr/bin/env python3
"""
Generate PNG images from Mermaid diagrams with comprehensive logging.
"""
import json
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List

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

def generate_image(mermaid_file: Path, output_file: Path, logger: logging.Logger) -> Dict:
    """Generate a PNG image from a Mermaid file."""
    # CRITICAL: Use -H (capital H) for height parameter
    cmd = [
        'mmdc',
        '-i', str(mermaid_file),
        '-o', str(output_file),
        '-w', '800',
        '-H', '1200',  # CRITICAL: Capital H for height!
        '--theme', 'default',
        '--backgroundColor', 'white'
    ]
    
    # Log the exact command
    logger.info(f"Executing command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        # Check if output file was created
        if output_file.exists():
            file_size = output_file.stat().st_size
            logger.info(f"✓ Generated: {output_file} (size: {file_size} bytes)")
            return {
                'status': 'success',
                'file': str(output_file),
                'size': file_size,
                'command': ' '.join(cmd)
            }
        else:
            logger.error(f"✗ Failed to generate: {output_file}")
            return {
                'status': 'failed',
                'file': str(output_file),
                'error': 'Output file not created',
                'command': ' '.join(cmd)
            }
            
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ Error generating {output_file}: {e.stderr}")
        return {
            'status': 'error',
            'file': str(output_file),
            'error': e.stderr,
            'command': ' '.join(cmd)
        }

def update_manifest(manifest_file: Path, results: List[Dict], logger: logging.Logger):
    """Update the manifest with image generation results."""
    with open(manifest_file, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    
    # Update diagram statuses
    for i, result in enumerate(results):
        if i < len(manifest['diagrams']):
            manifest['diagrams'][i]['image_status'] = result['status']
            if 'size' in result:
                manifest['diagrams'][i]['image_size'] = result['size']
            if 'error' in result:
                manifest['diagrams'][i]['error'] = result['error']
            manifest['diagrams'][i]['generation_command'] = result['command']
    
    manifest['image_generation_timestamp'] = datetime.now().isoformat()
    
    # Save updated manifest
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    
    logger.info(f"Updated manifest: {manifest_file}")

def main():
    """Main image generation process."""
    # Setup paths
    work_dir = Path('docs/markdown_mermaid')
    log_dir = Path('logs')
    
    # Setup logging
    log_file = log_dir / f"image_generation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = setup_logging(log_file)
    
    logger.info("=" * 60)
    logger.info("PHASE 3: IMAGE GENERATION")
    logger.info("=" * 60)
    
    # Load manifest
    manifest_file = work_dir / 'test-diagrams_manifest.json'
    with open(manifest_file, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    
    logger.info(f"Loaded manifest with {manifest['total_diagrams']} diagrams")
    
    # Generate images
    results = []
    success_count = 0
    
    for diagram in manifest['diagrams']:
        mermaid_file = work_dir / diagram['mermaid_file']
        image_file = work_dir / diagram['image_file']
        
        logger.info(f"Processing diagram {diagram['index']}: {mermaid_file}")
        result = generate_image(mermaid_file, image_file, logger)
        results.append(result)
        
        if result['status'] == 'success':
            success_count += 1
    
    # Update manifest
    update_manifest(manifest_file, results, logger)
    
    # Summary
    logger.info("=" * 60)
    logger.info("IMAGE GENERATION SUMMARY")
    logger.info(f"Total diagrams processed: {len(results)}")
    logger.info(f"Successfully generated: {success_count}")
    logger.info(f"Failed: {len(results) - success_count}")
    logger.info(f"Log file: {log_file}")
    logger.info("=" * 60)
    
    return {
        'total': len(results),
        'success': success_count,
        'failed': len(results) - success_count,
        'results': results
    }

if __name__ == "__main__":
    summary = main()
    print(json.dumps(summary, indent=2))