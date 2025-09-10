# Agent and Subagent Structure

## Overview
The document conversion pipeline uses a single main agent (workflow-orchestrator) that coordinates multiple specialized subagents.

## Main Agent
- **workflow-orchestrator** (`agents/workflow-orchestrator.md`)
  - Master orchestrator that coordinates the entire pipeline
  - Creates comprehensive logs
  - Validates each phase
  - Delegates work to specialized subagents

## Subagents
Located in `.opencode/subagents/`:

### Core Pipeline Subagents
1. **mermaid-extractor.prompt**
   - Extracts mermaid code blocks from markdown files
   - Saves as .mmd files in `docs/markdown_mermaid/mermaid/`

2. **image-generator.prompt**
   - Converts .mmd files to PNG images
   - Uses Mermaid CLI (mmdc)
   - Saves images to `docs/markdown_mermaid/images/`

3. **markdown-rebuilder.prompt**
   - Creates new markdown files with image links
   - Removes mermaid code blocks
   - Outputs to `docs/markdown_mermaid/`

### Conversion Subagents
4. **pdf-converter.prompt**
   - Specialized PDF conversion with validation
   - Uses pandoc with specific PDF settings
   - Validates image embedding with pdfimages

5. **word-converter.prompt**
   - Specialized Word conversion with validation
   - Uses pandoc for .docx output
   - Validates image embedding with unzip

6. **pandoc-converter.prompt**
   - General-purpose converter for both PDF and Word
   - Can be used instead of separate pdf/word converters
   - Comprehensive validation for both formats

### Utility Subagents
7. **file-organizer.prompt**
   - Organizes files into correct directory structure
   - Ensures proper file placement

8. **utf-sanitizer.prompt**
   - Sanitizes UTF-8 encoding issues
   - Cleans problematic characters

## Command Structure
Located in `.opencode/commands/`:

1. **convert-docs.md** - Full pipeline conversion
2. **convert-single.md** - Single file conversion
3. **clean-pipeline.md** - Clean up pipeline artifacts

## Pipeline Flow
```
1. workflow-orchestrator (main agent)
   ├── Phase 1: mermaid-extractor (subagent)
   ├── Phase 2: image-generator (subagent)
   ├── Phase 3: markdown-rebuilder (subagent)
   ├── Phase 4: pdf-converter (subagent)
   └── Phase 5: word-converter (subagent)
```

## Key Principles
- **Single Agent**: Only `workflow-orchestrator` is an agent
- **Multiple Subagents**: All other components are subagents
- **Delegation**: Agent uses Task tool to delegate to subagents
- **Logging**: Each subagent creates detailed logs
- **Validation**: Every phase includes validation steps
- **File Flow**: Strict directory structure must be maintained