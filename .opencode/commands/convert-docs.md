---
command: convert-docs
description: Convert markdown files with mermaid diagrams to PDF and Word documents using OpenCode subagents
---

Process all markdown files in docs/markdown/ directory using OpenCode Task tool:

1. Extract mermaid diagrams to docs/markdown_mermaid/mermaid/
2. Generate PNG images to docs/markdown_mermaid/images/
3. Create modified markdown with image links in docs/markdown_mermaid/
4. Convert to PDF in docs/pdf/ from markdown files found in docs/markdown_mermaid/
5. Convert to Word in docs/word/ from markdown files found in docs/markdown_mermaid/

## Usage with OpenCode Task Tool

Use the workflow-orchestrator agent which will coordinate all subagents:

1. Launch workflow-orchestrator with Task tool
2. Monitor progress through subagent delegation
3. Review final processing summary

## File naming conventions:
- Extracted mermaid: `<source>_NN_<description>.mmd`
- Generated images: `<source>_NN_<description>.png`
- Output files: `<source>.pdf` and `<source>.docx`

## Prerequisites
- mermaid CLI: `npm install -g @mermaid-js/mermaid-cli`
- pandoc: Install via package manager
- OpenCode Task tool access