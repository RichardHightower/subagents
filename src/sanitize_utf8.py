#!/usr/bin/env python3
"""
Sanitize UTF-8 characters that might cause issues with pandoc.
Phase 4 of the enhanced Mermaid-to-PDF/Word pipeline.
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def sanitize_content(content: str) -> tuple[str, List[str]]:
    """
    Sanitize problematic UTF-8 characters for pandoc compatibility.
    
    Args:
        content: Original markdown content
        
    Returns:
        Tuple of (sanitized content, list of changes made)
    """
    changes = []
    original = content
    
    # Common problematic characters and replacements
    replacements = {
        ''': "'",
        ''': "'",
        '"': '"',
        '"': '"',
        '–': '-',
        '—': '--',
        '…': '...',
        '•': '*',
        '×': 'x',
        '→': '->',
        '←': '<-',
        '↔': '<->',
        '⇒': '=>',
        '⇐': '<=',
        '⇔': '<=>',
        '≤': '<=',
        '≥': '>=',
        '≠': '!=',
        '≈': '~=',
        '±': '+/-',
        '∞': 'infinity',
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'JPY',
        '©': '(c)',
        '®': '(R)',
        '™': '(TM)',
        '°': 'deg',
        '²': '^2',
        '³': '^3',
        'µ': 'u',
        '÷': '/',
        '∂': 'd',
        '∑': 'SUM',
        '∏': 'PROD',
        '√': 'sqrt',
        '∫': 'INT',
        'α': 'alpha',
        'β': 'beta',
        'γ': 'gamma',
        'δ': 'delta',
        'ε': 'epsilon',
        'θ': 'theta',
        'λ': 'lambda',
        'μ': 'mu',
        'π': 'pi',
        'σ': 'sigma',
        'τ': 'tau',
        'φ': 'phi',
        'ω': 'omega',
        'Δ': 'Delta',
        'Σ': 'Sigma',
        'Ω': 'Omega'
    }
    
    # Apply replacements
    for char, replacement in replacements.items():
        if char in content:
            count = content.count(char)
            content = content.replace(char, replacement)
            changes.append(f"Replaced {count} instances of '{char}' with '{replacement}'")
    
    # Remove zero-width spaces and other invisible characters
    zero_width_chars = [
        '\u200b',  # Zero-width space
        '\u200c',  # Zero-width non-joiner
        '\u200d',  # Zero-width joiner
        '\ufeff',  # Zero-width no-break space
        '\u2060',  # Word joiner
    ]
    
    for char in zero_width_chars:
        if char in content:
            count = content.count(char)
            content = content.replace(char, '')
            changes.append(f"Removed {count} zero-width characters")
    
    # Normalize line endings
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove any remaining non-ASCII characters that might cause issues
    # Only if necessary - preserving most Unicode that pandoc can handle
    problematic_found = False
    for i, char in enumerate(content):
        if ord(char) > 127 and ord(char) not in range(0x80, 0x800):
            # Check if it's in a code block (preserve those)
            if not is_in_code_block(content, i):
                problematic_found = True
                break
    
    if problematic_found:
        # Create ASCII-safe version
        safe_content = []
        in_code = False
        for line in content.splitlines():
            if line.strip().startswith('```'):
                in_code = not in_code
            
            if in_code:
                safe_content.append(line)
            else:
                # Replace remaining non-ASCII with closest ASCII equivalent
                safe_line = ''.join(
                    char if ord(char) < 128 else '?' 
                    for char in line
                )
                if safe_line != line:
                    changes.append(f"Sanitized line: {line[:50]}...")
                safe_content.append(safe_line)
        
        content = '\n'.join(safe_content)
    
    return content, changes


def is_in_code_block(content: str, position: int) -> bool:
    """Check if a position is within a code block."""
    lines_before = content[:position].splitlines()
    code_fence_count = 0
    
    for line in lines_before:
        if line.strip().startswith('```'):
            code_fence_count += 1
    
    return code_fence_count % 2 == 1


def sanitize_file(input_path: Path, output_path: Path) -> Dict:
    """
    Sanitize a single markdown file.
    
    Args:
        input_path: Path to the input markdown file
        output_path: Path to save the sanitized file
        
    Returns:
        Dictionary with sanitization results
    """
    logger.info(f"Sanitizing: {input_path.name}")
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Sanitize content
        sanitized_content, changes = sanitize_content(content)
        
        # Only write if changes were made
        if changes:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(sanitized_content)
            
            logger.info(f"  Made {len(changes)} sanitization changes")
            for change in changes[:5]:  # Show first 5 changes
                logger.debug(f"    - {change}")
            
            return {
                "file": input_path.name,
                "output": output_path.name,
                "changes_count": len(changes),
                "changes": changes[:10]  # Store first 10 for manifest
            }
        else:
            # Copy as-is if no changes needed
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info("  No sanitization needed")
            return {
                "file": input_path.name,
                "output": output_path.name,
                "changes_count": 0,
                "changes": []
            }
    
    except Exception as e:
        logger.error(f"Error sanitizing {input_path}: {e}")
        return {
            "file": input_path.name,
            "error": str(e)
        }


def main():
    """Main sanitization function."""
    # Setup paths
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    input_dir = base_dir / "docs" / "markdown_mermaid"
    
    # Process markdown files in markdown_mermaid directory
    markdown_files = list(input_dir.glob("*.md"))
    
    if not markdown_files:
        logger.warning(f"No markdown files found in {input_dir}")
        return
    
    logger.info(f"Found {len(markdown_files)} markdown files to sanitize")
    
    # Sanitize each file
    sanitization_results = []
    files_changed = 0
    
    for md_file in sorted(markdown_files):
        # Create sanitized version with _sanitized suffix for tracking
        output_path = md_file.parent / f"{md_file.stem}_sanitized.md"
        result = sanitize_file(md_file, output_path)
        sanitization_results.append(result)
        
        if "error" not in result and result["changes_count"] > 0:
            files_changed += 1
        
        # Also overwrite the original for pandoc processing
        if "error" not in result:
            try:
                with open(output_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                with open(md_file, 'w', encoding='utf-8') as f:
                    f.write(content)
            except Exception as e:
                logger.error(f"Error updating original file: {e}")
    
    # Save sanitization manifest
    manifest = {
        "total_files": len(markdown_files),
        "files_changed": files_changed,
        "results": sanitization_results
    }
    
    manifest_path = input_dir / "sanitization_manifest.json"
    try:
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2)
        logger.info(f"Saved sanitization manifest to {manifest_path}")
    except Exception as e:
        logger.error(f"Error saving manifest: {e}")
    
    # Summary
    logger.info(f"\nUTF-8 sanitization complete:")
    logger.info(f"  Files processed: {len(markdown_files)}")
    logger.info(f"  Files changed: {files_changed}")
    logger.info(f"  Output directory: {input_dir}")


if __name__ == "__main__":
    main()