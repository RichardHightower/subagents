#!/usr/bin/env python3
"""
Enhanced Mermaid-to-PDF/Word Pipeline Runner
Executes all 6 phases of the document conversion pipeline
"""

import subprocess
import sys
from pathlib import Path

def run_phase(phase_name: str, script_path: str) -> bool:
    """
    Run a pipeline phase.
    
    Args:
        phase_name: Name of the phase
        script_path: Path to the Python script
        
    Returns:
        True if successful, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"PHASE: {phase_name}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=False,
            text=True
        )
        return result.returncode == 0
    except Exception as e:
        print(f"Error running {phase_name}: {e}")
        return False

def main():
    """Main pipeline runner."""
    print("ENHANCED MERMAID-TO-PDF/WORD PIPELINE")
    print("="*60)
    
    # Define pipeline phases
    phases = [
        ("1. Extract Mermaid Diagrams", "src/extract_mermaid.py"),
        ("2. Generate PNG Images (with -H parameter)", "src/generate_images.py"),
        ("3. Rebuild Markdown with Scaling", "src/rebuild_markdown_with_scaling.py"),
        ("4. Validate Scaling Attributes", "src/validate_markdown_scaling.py"),
        ("5. Generate PDF and Word Documents", "src/generate_documents.py")
    ]
    
    # Run each phase
    for phase_name, script_path in phases:
        if not Path(script_path).exists():
            print(f"Error: {script_path} not found")
            return
        
        if not run_phase(phase_name, script_path):
            print(f"\nPipeline failed at: {phase_name}")
            return
    
    print("\n" + "="*60)
    print("PIPELINE COMPLETE!")
    print("="*60)
    print("\nGenerated outputs:")
    print("  - Mermaid files: docs/markdown_mermaid/mermaid/")
    print("  - PNG images: docs/markdown_mermaid/images/")
    print("  - Rebuilt markdown: docs/markdown_mermaid/")
    print("  - PDF documents: docs/pdf/")
    print("  - Word documents: docs/word/")
    print("\nManifest files:")
    print("  - docs/markdown_mermaid/mermaid/article_extraction_manifest.json")
    print("  - docs/markdown_mermaid/images/image_generation_manifest.json")
    print("  - docs/markdown_mermaid/rebuild_manifest.json")
    print("  - docs/document_generation_manifest.json")

if __name__ == "__main__":
    main()
