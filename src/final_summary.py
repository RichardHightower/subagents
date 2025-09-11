#!/usr/bin/env python3
"""
Final summary and organization of the pipeline results.
Phase 6 of the enhanced Mermaid-to-PDF/Word pipeline.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def collect_results() -> Dict:
    """Collect all manifest files and summarize results."""
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    markdown_mermaid_dir = base_dir / "docs" / "markdown_mermaid"
    pdf_dir = base_dir / "docs" / "pdf"
    word_dir = base_dir / "docs" / "word"
    
    results = {
        "extraction": {},
        "generation": {},
        "rebuild": {},
        "sanitization": {},
        "conversion": {},
        "outputs": {
            "pdfs": [],
            "words": []
        }
    }
    
    # Load extraction manifest
    extraction_manifest = markdown_mermaid_dir / "extraction_manifest.json"
    if extraction_manifest.exists():
        with open(extraction_manifest, 'r') as f:
            results["extraction"] = json.load(f)
    
    # Load generation manifest
    generation_manifest = markdown_mermaid_dir / "generation_manifest.json"
    if generation_manifest.exists():
        with open(generation_manifest, 'r') as f:
            results["generation"] = json.load(f)
    
    # Load rebuild manifest
    rebuild_manifest = markdown_mermaid_dir / "rebuild_manifest.json"
    if rebuild_manifest.exists():
        with open(rebuild_manifest, 'r') as f:
            results["rebuild"] = json.load(f)
    
    # Load sanitization manifest
    sanitization_manifest = markdown_mermaid_dir / "sanitization_manifest.json"
    if sanitization_manifest.exists():
        with open(sanitization_manifest, 'r') as f:
            results["sanitization"] = json.load(f)
    
    # Load conversion manifest
    conversion_manifest = markdown_mermaid_dir / "conversion_manifest.json"
    if conversion_manifest.exists():
        with open(conversion_manifest, 'r') as f:
            results["conversion"] = json.load(f)
    
    # List actual output files
    results["outputs"]["pdfs"] = [f.name for f in pdf_dir.glob("*.pdf")]
    results["outputs"]["words"] = [f.name for f in word_dir.glob("*.docx")]
    
    return results


def print_summary(results: Dict):
    """Print a comprehensive summary of the pipeline execution."""
    print("\n" + "="*70)
    print("ENHANCED MERMAID-TO-PDF/WORD PIPELINE - FINAL SUMMARY")
    print("="*70 + "\n")
    
    # Phase 1: Extraction
    if results["extraction"]:
        print("PHASE 1: MERMAID EXTRACTION")
        print("-" * 40)
        print(f"  Files processed: {results['extraction'].get('total_files', 0)}")
        print(f"  Diagrams extracted: {results['extraction'].get('total_diagrams', 0)}")
        print()
    
    # Phase 2: Image Generation
    if results["generation"]:
        print("PHASE 2: IMAGE GENERATION (with -H parameter)")
        print("-" * 40)
        print(f"  Total diagrams: {results['generation'].get('total_files', 0)}")
        print(f"  Successfully generated: {results['generation'].get('successful', 0)}")
        print(f"  Failed: {results['generation'].get('failed', 0)}")
        print()
    
    # Phase 3: Markdown Rebuild
    if results["rebuild"]:
        print("PHASE 3: MARKDOWN REBUILD (with scaling attributes)")
        print("-" * 40)
        print(f"  Files processed: {results['rebuild'].get('total_files', 0)}")
        print(f"  Successfully rebuilt: {results['rebuild'].get('successful', 0)}")
        print()
    
    # Phase 4: UTF-8 Sanitization
    if results["sanitization"]:
        print("PHASE 4: UTF-8 SANITIZATION")
        print("-" * 40)
        print(f"  Files processed: {results['sanitization'].get('total_files', 0)}")
        print(f"  Files with changes: {results['sanitization'].get('files_changed', 0)}")
        print()
    
    # Phase 5: Document Conversion
    if results["conversion"]:
        print("PHASE 5: DOCUMENT CONVERSION (pandoc --verbose)")
        print("-" * 40)
        print(f"  Total files: {results['conversion'].get('total_files', 0)}")
        print(f"  PDF conversions:")
        print(f"    Successful: {results['conversion'].get('pdf_successful', 0)}")
        print(f"    Failed: {results['conversion'].get('pdf_failed', 0)}")
        print(f"  Word conversions:")
        print(f"    Successful: {results['conversion'].get('word_successful', 0)}")
        print(f"    Failed: {results['conversion'].get('word_failed', 0)}")
        print()
    
    # Phase 6: Final Outputs
    print("PHASE 6: FINAL OUTPUTS")
    print("-" * 40)
    print(f"  PDF documents created: {len(results['outputs']['pdfs'])}")
    if results['outputs']['pdfs']:
        for pdf in sorted(results['outputs']['pdfs']):
            print(f"    ✓ {pdf}")
    
    print(f"\n  Word documents created: {len(results['outputs']['words'])}")
    if results['outputs']['words']:
        for word in sorted(results['outputs']['words']):
            print(f"    ✓ {word}")
    
    print("\n" + "="*70)
    print("PIPELINE EXECUTION COMPLETE")
    print("="*70)
    
    # Special focus on architecture-diagrams.md
    print("\nSPECIAL FOCUS: architecture-diagrams.md")
    print("-" * 40)
    
    # Check extraction
    if results["extraction"] and "files" in results["extraction"]:
        arch_data = results["extraction"]["files"].get("architecture-diagrams.md", {})
        if arch_data:
            print(f"  Diagrams extracted: {arch_data.get('diagram_count', 0)}")
    
    # Check PDF/Word generation
    pdf_exists = "architecture-diagrams.pdf" in results["outputs"]["pdfs"]
    word_exists = "architecture-diagrams.docx" in results["outputs"]["words"]
    
    print(f"  PDF generated: {'✓ YES' if pdf_exists else '✗ NO'}")
    print(f"  Word generated: {'✓ YES' if word_exists else '✗ NO'}")
    
    # Location
    print(f"\n  Output locations:")
    if pdf_exists:
        print(f"    PDF: docs/pdf/architecture-diagrams.pdf")
    if word_exists:
        print(f"    Word: docs/word/architecture-diagrams.docx")
    
    print()


def main():
    """Main summary function."""
    logger.info("Collecting pipeline results...")
    results = collect_results()
    
    # Save comprehensive summary
    base_dir = Path("/Users/richardhightower/src/doc-agents")
    summary_path = base_dir / "docs" / "pipeline_summary.json"
    
    try:
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Saved comprehensive summary to {summary_path}")
    except Exception as e:
        logger.error(f"Error saving summary: {e}")
    
    # Print summary
    print_summary(results)


if __name__ == "__main__":
    main()