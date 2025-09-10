# File Location Rules for OpenCode Agents

## 🚨 CRITICAL: Python Script Location 🚨

**ALL Python scripts MUST be saved in the `src/` directory**

### ✅ CORRECT Examples:
- `src/extract_mermaid.py`
- `src/generate_images.py`
- `src/convert_to_pdf.py`
- `src/process_markdown.py`
- `src/fix_paths.py`

### ❌ WRONG Examples (NEVER DO THIS):
- `extract_mermaid.py` (root directory)
- `./extract_mermaid.py` (root directory)
- `../extract_mermaid.py` (parent directory)
- `docs/extract_mermaid.py` (docs directory)
- `/tmp/extract_mermaid.py` (temp directory)

## Directory Structure

```
doc-agents/                 # Project root
├── src/                   # ALL Python scripts go here
│   ├── extract_mermaid.py
│   ├── generate_images.py
│   ├── convert_to_pdf.py
│   └── [any other .py files]
├── docs/                  # Documentation files only
│   ├── markdown/          # Source markdown files
│   ├── markdown_mermaid/  # Processed markdown
│   │   ├── images/       # Generated PNG/SVG images
│   │   └── mermaid/      # Extracted .mmd files
│   ├── pdf/              # PDF output documents
│   └── word/             # Word output documents
├── .opencode/            # Agent configurations
│   ├── agents/           # Agent prompts
│   └── subagents/        # Subagent prompts
├── AGENTS.md             # Agent documentation
└── CLAUDE.md             # Claude configuration

```

## Rules for All Agents

1. **Before creating any Python script**, check if you're saving to `src/`
2. **When using Write tool**, always prefix Python files with `src/`
3. **When running Python scripts**, use: `python3 src/script_name.py`
4. **Never save Python files** in:
   - Project root directory
   - docs/ directory
   - .opencode/ directory
   - Any temporary directory

## Common Mistakes to Avoid

### ❌ Wrong:
```python
# Agent creates file without path
Write(filePath="extract_mermaid.py", content=...)
```

### ✅ Correct:
```python
# Agent creates file in src directory
Write(filePath="src/extract_mermaid.py", content=...)
```

### ❌ Wrong:
```bash
# Running script from root
python3 extract_mermaid.py
```

### ✅ Correct:
```bash
# Running script from src
python3 src/extract_mermaid.py
```

## Enforcement in Agent Prompts

All agent and subagent prompts should include:

```markdown
## 🚨 CRITICAL: File Location Rules 🚨
**ALL Python scripts MUST be saved in `src/` directory**
- ✅ CORRECT: `src/your_script.py`
- ❌ WRONG: `your_script.py` or `./your_script.py`
```

## Validation Commands

To check if Python files are in the correct location:

```bash
# Check for Python files in root (should be empty)
ls -la *.py 2>/dev/null

# Check Python files in src (should contain all scripts)
ls -la src/*.py

# Find all Python files in project
find . -name "*.py" -type f | grep -v ".venv"
```

## For Workflow Orchestrator

When delegating to subagents, always include:
```
"Remember to save any Python scripts in the src/ directory, not in the project root."
```

## Cleanup Commands

If Python files end up in the wrong location:

```bash
# Move Python files from root to src
mv *.py src/ 2>/dev/null

# Remove temporary Python files
rm -f /tmp/*.py

# Clean up JSON/temp files from root
rm -f *.json *.tmp *.log
```

## Remember

- **Quality Control**: Always verify file locations before completing a task
- **Consistency**: All agents must follow the same rules
- **Documentation**: Update this file if new file types need location rules
- **Validation**: Check file locations as part of your validation process

---

**This is a mandatory requirement for all agents. Failure to follow these rules will result in project disorganization and potential conflicts.**