# How to Use the Custom Doc-Agents

## Understanding Claude Code Agents

Claude Code has two types of agents:

1. **Built-in agents** (like `requirements-documenter`, `code-quality-reviewer`, etc.) - These are pre-installed with Claude Code
2. **Custom agents** (like the ones in `.claude/agents/`) - These are project-specific guidelines

## Using Your Custom Agents

Your custom agents in `.claude/agents/` are **reference implementations** that describe how to perform specific tasks. They're not directly executable like built-in agents, but serve as detailed instructions.

### Method 1: Manual Execution Following Agent Instructions

Ask Claude to follow the instructions in a specific agent file:

```
"Follow the workflow described in .claude/agents/workflow-orchestrator.md to convert the markdown files"
```

```
"Use the instructions in .claude/agents/mermaid-extractor.md to extract all mermaid diagrams from docs/markdown/"
```

### Method 2: Using the Task Tool with Built-in Agents

You can use the built-in `general-purpose` agent to execute complex workflows:

```
"Use the general-purpose agent to follow the workflow in .claude/agents/workflow-orchestrator.md"
```

### Method 3: Step-by-Step Execution

Execute each agent's responsibilities manually:

```
# Step 1: Extract Mermaid diagrams
"Following .claude/agents/mermaid-extractor.md, extract all mermaid blocks from docs/markdown/ files"

# Step 2: Generate images
"Following .claude/agents/image-generator.md, generate PNG images from the .mmd files"

# Step 3: Rebuild markdown
"Following .claude/agents/markdown-rebuilder.md, create new markdown with image links"

# Step 4: Convert to PDF/Word
"Following .claude/agents/pandoc-converter.md, convert the markdown to PDF and Word"
```

### Method 4: Using Commands

Use the custom command created:

```
/convert-docs
```

## Complete Workflow Example

To convert your documentation from markdown to PDF/Word:

```
"I need to convert all markdown files in docs/markdown/ to PDF and Word formats. 
Please follow the complete workflow described in .claude/agents/workflow-orchestrator.md, 
which coordinates all the other agents to:
1. Extract mermaid diagrams (.claude/agents/mermaid-extractor.md)
2. Generate images (.claude/agents/image-generator.md)
3. Rebuild markdown (.claude/agents/markdown-rebuilder.md)
4. Convert to PDF/Word (.claude/agents/pandoc-converter.md)
5. Handle UTF errors if needed (.claude/agents/utf-sanitizer.md)
6. Organize files (.claude/agents/file-organizer.md)"
```

## Agent Capabilities Reference

### workflow-orchestrator
- **Purpose**: Main coordinator for the entire pipeline
- **Tools**: Read, Write, Bash, Glob, Task
- **Use when**: You want to run the complete conversion workflow

### mermaid-extractor
- **Purpose**: Extract mermaid diagrams from markdown files
- **Tools**: Read, Write, Glob
- **Use when**: You need to extract and catalog mermaid diagrams

### image-generator
- **Purpose**: Generate PNG/SVG images from .mmd files
- **Tools**: Bash, Write, Read, Glob
- **Use when**: You need to convert mermaid code to images

### markdown-rebuilder
- **Purpose**: Replace mermaid blocks with image references
- **Tools**: Read, Write, Glob
- **Use when**: You need to create markdown with embedded images

### pandoc-converter
- **Purpose**: Convert markdown to PDF and Word formats
- **Tools**: Bash, Read, Write
- **Use when**: You need to generate PDF or Word documents

### utf-sanitizer
- **Purpose**: Clean UTF-8 encoding issues
- **Tools**: Read, Write
- **Use when**: Pandoc reports UTF encoding errors

### file-organizer
- **Purpose**: Manage directory structure and file organization
- **Tools**: Bash, Write, Read, Glob
- **Use when**: You need to organize project files

## Prerequisites

Before using these agents, ensure you have:

1. **Mermaid CLI installed**: 
   ```bash
   npm install -g @mermaid-js/mermaid-cli
   ```

2. **Pandoc installed**:
   ```bash
   # macOS
   brew install pandoc
   
   # Ubuntu/Debian
   sudo apt-get install pandoc
   ```

3. **Proper directory structure**:
   ```
   docs/
   ├── markdown/           # Your source markdown files
   ├── markdown_mermaid/   # Will be created by agents
   │   ├── images/
   │   └── mermaid/
   ├── pdf/               # Will be created by agents
   └── word/              # Will be created by agents
   ```

## Testing the Agents

To test if everything is working:

1. Place a markdown file with mermaid diagrams in `docs/markdown/`
2. Run: `"Process the test file following .claude/agents/workflow-orchestrator.md"`
3. Check outputs in `docs/pdf/` and `docs/word/`

## Troubleshooting

### Agents don't appear in `/agents` command
This is normal - custom agents in `.claude/agents/` are reference documents, not executable agents like the built-in ones.

### Mermaid CLI not found
Install it: `npm install -g @mermaid-js/mermaid-cli`

### Pandoc errors
Install Pandoc and required LaTeX packages for PDF generation

### UTF-8 errors
The utf-sanitizer agent will automatically handle these when invoked

## Summary

Your custom agents are detailed instruction sets that Claude can follow to perform complex tasks. While they don't appear in the `/agents` list (which shows built-in agents), they provide comprehensive guidance for document conversion workflows. Use them by asking Claude to follow the instructions in the specific agent files.