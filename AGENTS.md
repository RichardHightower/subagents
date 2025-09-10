# AGENTS.md - Mermaid-to-PDF Documentation Pipeline

## Build/Lint/Test Commands

### Prerequisites Check
```bash
mmdc --version          # Check Mermaid CLI installation
pandoc --version        # Check Pandoc installation
```

### Core Processing Commands
```bash
# Generate PNG from mermaid file
mmdc -i input.mmd -o output.png

# Convert markdown to PDF with scaling
pandoc input.md -o output.pdf

# Convert markdown to Word with scaling
pandoc input.md -o output.docx

# Rebuild markdown with image scaling
python src/rebuild_markdown_with_scaling.py docs/markdown/input.md docs/markdown_mermaid/output.md

# Validate markdown scaling attributes
python src/validate_markdown_scaling.py docs/markdown_mermaid/

# Run full conversion pipeline
convert-docs           # Custom command via .claude/commands/ or .opencode/commands/
```

### Single File Conversion Commands
```bash
# Convert single file with full pipeline and scaling
convert-single docs/markdown/test-diagrams.md

# Validate scaling after conversion
python src/validate_markdown_scaling.py docs/markdown_mermaid/test-diagrams.md

# Test PDF conversion with scaling
pandoc docs/markdown_mermaid/test.md -o test.pdf --resource-path=docs/markdown_mermaid

# Test Word conversion with scaling
pandoc docs/markdown_mermaid/test.md -o test.docx --resource-path=docs/markdown_mermaid
```

### OpenCode Task Tool Commands
```bash
# Launch workflow orchestrator
Task(description="Convert docs pipeline", prompt="Run full documentation conversion using subagents", subagent_type="general")

# Individual subagent execution
Task(description="Extract diagrams", prompt="[content from .opencode/subagents/mermaid-extractor.prompt]", subagent_type="general")
```

## Code Style Guidelines

### Python Standards
- **File Location**: ALL Python scripts MUST be saved in `src/` directory, NEVER in project root
- **PEP 8**: Follow Python Enhancement Proposal 8 for code style
- **Type Hints**: Use type annotations for function parameters and return values
- **Docstrings**: Use Google-style docstrings for all public functions
- **Imports**: Group imports (stdlib, third-party, local) with blank lines between groups

### File Organization
- **Python Scripts**: ALL scripts MUST be in `src/` directory (e.g., `src/extract_mermaid.py`)
- **Agent Files**: Place in `.opencode/agents/` with descriptive names
- **Commands**: Place in `.opencode/commands/` for custom CLI commands
- **Documentation**: Use markdown files in `docs/markdown/` for source content

### Naming Conventions
- **Files**: `snake_case` for Python files, `kebab-case` for markdown
- **Functions**: `snake_case` with descriptive names
- **Variables**: `snake_case`, avoid single-letter variables except in loops
- **Classes**: `PascalCase` for class names
- **Constants**: `UPPER_SNAKE_CASE`

### Error Handling
- **Try/Except**: Use specific exception types, avoid bare `except:`
- **Logging**: Use Python's logging module instead of print statements
- **Graceful Degradation**: Handle UTF-8 encoding issues with sanitization
- **User Feedback**: Provide clear error messages for CLI operations

### Mermaid Diagram Standards
- **File Naming**: `<source_name>_NN_<short_description>.mmd`
- **Image Output**: Same basename with `.png` extension
- **Diagram Types**: Use appropriate mermaid diagram types (flowchart, sequence, etc.)
- **Complexity**: Keep diagrams readable, break complex diagrams into multiple files
- **Image Scaling**: MANDATORY - All images MUST have scaling attributes:
  - Very tall (height > 700px): `{height=60%}`
  - Tall (height > 600px): `{height=70%}`
  - Wide (width > 600px): `{width=70%}`
  - Default: `{width=70%}`

### Documentation Pipeline
- **Source Location**: `docs/markdown/` for input files
- **Processing Directory**: `docs/markdown_mermaid/` for intermediate files
- **Output Directories**: `docs/pdf/` and `docs/word/` for final documents
- **File Tracking**: Maintain manifest files for processing status
- **Validation Required**: Run `validate_markdown_scaling.py` before PDF/Word conversion
- **Scaling Enforcement**: All markdown rebuilds MUST apply scaling attributes

### Agent Development
- **Tool Usage**: Leverage available tools (Read, Write, Bash, Glob, Task)
- **Delegation**: Use sub-agents for specialized tasks
- **Error Recovery**: Implement retry logic for external tool failures
- **Progress Reporting**: Provide status updates during long operations

### OpenCode Subagent Development
- **Task Tool**: Use Task tool with `subagent_type="general"` for subagent coordination
- **Prompt Files**: Store detailed prompts in `.opencode/subagents/*.prompt`
- **JSON Outputs**: Return structured JSON results from all subagents
- **Stateless Design**: Each subagent should be self-contained and stateless
- **Configuration**: Use `.opencode/config.yml` for pipeline settings