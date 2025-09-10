---
command: convert-single
description: Convert a single markdown file with mermaid diagrams to PDF and Word documents using workflow-orchestrator
---

# Usage 
```
convert-single docs/markdown/<file.md>

or 

convert-single <file.md>
```

## Process Overview

Processes a single markdown file using the **workflow-orchestrator** agent to ensure:
- Proper image scaling attributes
- Comprehensive logging
- Full validation at each phase
- No half measures - complete pipeline execution

## Pipeline Phases

The workflow-orchestrator will execute ALL phases:

### Phase 0: Environment Setup & File Organization
- Check environment (mmdc, pandoc versions)
- Clean previous runs for this file
- Create fresh directory structure
- Initialize processing manifest

### Phase 1: Mermaid Extraction
- Extract mermaid diagrams to `docs/markdown_mermaid/mermaid/<basename>_NN_*.mmd`
- Log every extraction with file details

### Phase 2: Image Generation
- Generate PNG images with proper dimensions
- Save to `docs/markdown_mermaid/images/`
- Verify all images generated successfully

### Phase 3: Markdown Rebuild with MANDATORY Scaling
- Create `docs/markdown_mermaid/<file.md>` 
- Replace ALL mermaid blocks with scaled image references
- **CRITICAL**: Apply scaling attributes based on image dimensions:
  - Very tall (height > 700px): `{height=60%}`
  - Tall (height > 600px): `{height=70%}`
  - Wide (width > 600px): `{width=70%}`
  - Default: `{width=70%}`
- **VALIDATE**: No mermaid blocks remain
- **VALIDATE**: All images have scaling attributes

### Phase 4: PDF Conversion
- Convert from `docs/markdown_mermaid/<file.md>` (NOT original)
- Ensure images are properly embedded
- Validate with `pdfimages -list`

### Phase 5: Word Conversion
- Convert from `docs/markdown_mermaid/<file.md>` (NOT original)
- Ensure images are properly embedded
- Validate with `unzip -l | grep media`

## Implementation

**ALWAYS use the workflow-orchestrator agent via Task tool:**

```
Task(
  description="Single file conversion",
  prompt="Use the workflow-orchestrator agent to convert the single file {filename} with FULL pipeline execution including:
    - Environment setup and validation
    - Mermaid extraction
    - Image generation with proper sizing
    - Markdown rebuild with MANDATORY scaling attributes
    - PDF conversion from markdown_mermaid source
    - Word conversion from markdown_mermaid source
    - Comprehensive logging to logs/ directory
    - Full validation at each phase
    
  CRITICAL REQUIREMENTS:
  1. Create master log file with timestamp
  2. Execute ALL phases (0-5) for this single file
  3. Apply scaling attributes to ALL images
  4. Validate outputs at each phase
  5. Ensure PDF/Word use markdown_mermaid/ sources
  6. Verify images are properly embedded
  7. Return comprehensive JSON summary
  
  Target file: {filename}
  
  Execute the FULL workflow with NO shortcuts.",
  subagent_type="general"
)
```

## Validation Requirements

The workflow-orchestrator MUST:
1. Create comprehensive logs in `logs/` directory
2. Validate NO mermaid blocks remain in rebuilt markdown
3. Validate ALL images have scaling attributes
4. Check images are embedded in PDF/Word outputs
5. Return detailed JSON summary with status

## File Naming Conventions
- Extracted mermaid: `<basename>_NN_<description>.mmd`
- Generated images: `<basename>_NN_<description>.png`
- Rebuilt markdown: `<basename>.md` with scaling attributes
- Output files: `<basename>.pdf` and `<basename>.docx`

## Prerequisites
- mermaid CLI: `npm install -g @mermaid-js/mermaid-cli`
- pandoc: Install via package manager
- Python 3.x for validation scripts
- OpenCode Task tool access

## Expected Output

After successful execution:
- `docs/markdown_mermaid/<file.md>` - Rebuilt with scaled images
- `docs/pdf/<file.pdf>` - PDF with properly embedded images
- `docs/word/<file.docx>` - Word with properly embedded images
- `logs/workflow_log_YYYYMMDD_HHMMSS.md` - Complete execution log
- JSON summary with validation results