# OpenCode Migration Guide

This guide explains how to port the Claude Code subagent system to OpenCode subagents.

## Key Differences

### 1. Directory Structure
**Claude Code:**
```
.claude/
├── agents/          # Individual agent markdown files
├── commands/        # Custom command definitions
└── settings.local.json
```

**OpenCode:**
```
.opencode/
├── agents/          # Main orchestrator agent
├── subagents/       # Subagent prompt files (.prompt)
├── commands/        # Adapted command definitions
└── config.yml       # Pipeline configuration
```

### 2. Agent Communication
**Claude Code:** Direct delegation between agents using markdown-based definitions
**OpenCode:** Uses Task tool with `subagent_type="general"` and detailed prompts

### 3. Subagent Definition Format
**Claude Code:** Markdown files with frontmatter metadata
**OpenCode:** Plain text prompt files with structured instructions

## Migration Steps

### 1. Create OpenCode Directory Structure
```bash
mkdir -p .opencode/{agents,subagents,commands}
```

### 2. Convert Agent Definitions
- **Workflow Orchestrator**: Adapt to use Task tool instead of direct delegation
- **Subagents**: Convert markdown definitions to detailed prompt files
- **Commands**: Update to reference OpenCode Task tool usage

### 3. Update Workflow Logic
Replace direct agent calls with Task tool invocations:

```python
# Instead of: delegate to mermaid-extractor
# Use: Task(description="Extract diagrams", prompt=subagent_prompt, subagent_type="general")
```

### 4. Adapt Tool Usage
Ensure all tools used are available in OpenCode:
- ? Read, Write, Bash, Glob, Task (available)
- ?? Verify any custom tools are supported

## Usage with OpenCode

### Running the Pipeline
```bash
# Launch workflow orchestrator
Task(description="Convert docs pipeline", prompt="Run full documentation conversion pipeline", subagent_type="general")
```

### Individual Subagent Execution
```bash
# Extract mermaid diagrams
Task(description="Extract mermaid diagrams", prompt="[content from mermaid-extractor.prompt]", subagent_type="general")

# Generate images
Task(description="Generate PNG images", prompt="[content from image-generator.prompt]", subagent_type="general")
```

## Benefits of OpenCode Port

1. **Unified Tool System**: Single Task tool for all subagent coordination
2. **Detailed Prompts**: More explicit instructions for complex tasks
3. **Error Handling**: Built-in retry logic through Task tool
4. **Stateless Design**: Each subagent is self-contained
5. **JSON Outputs**: Structured results from all subagents

## Configuration

Use `.opencode/config.yml` to define:
- Subagent capabilities and tools
- Pipeline directory structure
- Prerequisites and error handling
- Tool requirements

## Testing the Migration

1. Test individual subagents with Task tool
2. Verify tool compatibility
3. Run full pipeline with workflow orchestrator
4. Compare outputs with Claude Code version
5. Update AGENTS.md with OpenCode-specific commands