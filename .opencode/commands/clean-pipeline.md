---
command: clean-pipeline
description: Clean all generated files and logs for a fresh pipeline run
---

Remove all generated files from previous pipeline runs to ensure a clean start:

1. Remove all generated directories:
   - `docs/markdown_mermaid/` - Intermediate files
   - `docs/pdf/` - PDF outputs
   - `docs/word/` - Word outputs
   - `logs/` - All log files

2. Remove Python scripts from src/:
   - `src/*.py` - All Python scripts

3. Remove temporary files:
   - `mermaid-config.json`
   - `workflow_summary.json`
   - Any `.mmd` files in root

This ensures the pipeline runs from scratch with no artifacts from previous runs.

## Commands to execute:
```bash
# Remove generated directories
rm -rf docs/markdown_mermaid/
rm -rf docs/pdf/
rm -rf docs/word/
rm -rf logs/

# Remove Python scripts
rm -f src/*.py

# Remove temporary files
rm -f mermaid-config.json
rm -f workflow_summary.json
rm -f *.mmd

echo "Pipeline cleaned - ready for fresh run"
```