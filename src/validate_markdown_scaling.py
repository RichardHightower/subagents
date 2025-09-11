#!/usr/bin/env python3
"""
Markdown Scaling Validator
Validates that all images in markdown files have proper scaling attributes
"""

import re
from pathlib import Path
from typing import List, Tuple

def validate_scaling_in_file(markdown_file: Path) -> Tuple[int, List[str]]:
    """
    Validate that all images have scaling attributes.
    
    Args:
        markdown_file: Path to markdown file
        
    Returns:
        Tuple of (number of issues, list of issue descriptions)
    """
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match image links
    pattern = r'!\[([^\]]*)\]\(([^\)]+)\)(\{[^\}]*\})?'
    matches = re.findall(pattern, content)
    
    issues = []
    for alt_text, image_path, scaling in matches:
        # Skip example/placeholder images
        if 'filename.png' in image_path or 'Description' in alt_text:
            continue
            
        if not scaling:
            issues.append(f"Missing scaling attribute for image: {image_path}")
        elif scaling not in ['{width=70%}', '{height=60%}', '{height=70%}']:
            issues.append(f"Invalid scaling attribute '{scaling}' for image: {image_path}")
    
    return len(issues), issues

def main():
    """Main validation function."""
    import sys
    
    if len(sys.argv) > 1:
        target_path = Path(sys.argv[1])
    else:
        target_path = Path('docs/markdown_mermaid')
    
    if target_path.is_file():
        markdown_files = [target_path]
    else:
        markdown_files = list(target_path.glob('*.md'))
    
    if not markdown_files:
        print(f"No markdown files found in {target_path}")
        return
    
    print(f"Validating scaling attributes in {len(markdown_files)} file(s)...")
    print("=" * 50)
    
    total_issues = 0
    for markdown_file in markdown_files:
        print(f"\nChecking: {markdown_file.name}")
        issue_count, issues = validate_scaling_in_file(markdown_file)
        
        if issue_count == 0:
            print("  ✓ All images have proper scaling attributes")
        else:
            print(f"  ✗ Found {issue_count} issue(s):")
            for issue in issues:
                print(f"    - {issue}")
        
        total_issues += issue_count
    
    print("\n" + "=" * 50)
    if total_issues == 0:
        print("✓ Validation passed: All images have proper scaling attributes")
    else:
        print(f"✗ Validation failed: {total_issues} issue(s) found")
        sys.exit(1)

if __name__ == "__main__":
    main()
