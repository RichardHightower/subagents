# OpenCode Agents: Building a Self-Healing Documentation Pipeline Through Iterative Agent Development

## The Evolution from Claude Code to OpenCode: A Developer's Journey

When I first created my documentation pipeline using Claude Code's no-code agents, it worked brilliantly—most of the time. Seven AI agents collaborated seamlessly, extracting Mermaid diagrams, generating images, and producing professional PDFs and Word documents. But as I pushed the system harder, cracks began to show. Images wouldn't embed properly. UTF-8 errors would break conversions. Files would scatter across the wrong directories.

That's when I discovered OpenCode—and everything changed. OpenCode is an open-source AI coding agent built specifically for the terminal, offering advanced code completion, editing, and automation directly in your command-line workflow. Instead of simply describing what I wanted in natural language, I could now engineer precise, self-healing agents with validation gates, error recovery, and sophisticated orchestration. This is the story of how I transformed a working-but-fragile Claude Code pipeline into a production-ready OpenCode system through iterative development, learning from failures, and building intelligence into every layer.

## Understanding OpenCode: The Terminal-Native AI Revolution

### What is OpenCode?

OpenCode represents a fundamental shift in AI-assisted development. Unlike web-based tools or IDE plugins, OpenCode runs entirely within your terminal, providing a powerful Text User Interface (TUI) built with Bubble Tea. It supports over 75 language models including Anthropic Claude, OpenAI GPT, Google Gemini, and local models—all switchable on the fly.

The architecture leverages the Language Server Protocol (LSP) for deep code intelligence, enabling context-aware suggestions, real-time diagnostics, and precise code navigation. This terminal-native approach means developers never leave their workflow, maintaining focus and productivity.

### OpenCode vs Claude Code: A Technical Comparison

| Feature | OpenCode | Claude Code |
|---------|----------|-------------|
| **Environment** | Terminal-native with rich TUI | Web-based interface |
| **Open Source** | Yes, fully open-source | Proprietary |
| **Model Support** | 75+ providers (Claude, GPT, Gemini, local) | Claude models only |
| **LSP Integration** | Deep, built-in code intelligence | Limited |
| **Scriptability** | Full non-interactive mode | Limited automation |
| **Customization** | Highly configurable (themes, keybinds, agents) | Minimal |
| **Agent Architecture** | JSON/Markdown config with subagents | Natural language only |
| **Session Management** | Multi-session with sharing | Single session |
| **Cost** | Free (except API keys) | Subscription required |

## The OpenCode Paradigm: Beyond Natural Language

### What Makes OpenCode Different

While Claude Code pioneered the natural language approach to agent development, OpenCode takes it further by introducing:

- **Structured Agent Configuration**: Agents defined through JSON/Markdown with precise control over model, tools, and permissions
- **Terminal-First Architecture**: Complete integration with command-line workflows using a sophisticated TUI
- **Multi-Model Flexibility**: Support for 75+ LLMs with hot-swapping capabilities
- **LSP-Powered Intelligence**: Deep code understanding through Language Server Protocol integration
- **Manifest-Driven Architecture**: Every operation creates detailed JSON manifests for tracking, recovery, and debugging
- **Validation Gates**: Mandatory checkpoints that prevent cascading failures
- **Self-Healing Capabilities**: Agents that detect and fix their own errors
- **Hierarchical Orchestration**: Main agents coordinate specialized subagents with precise delegation patterns

### The Architecture That Emerged

Through months of iteration, our OpenCode pipeline evolved into this sophisticated structure:

```mermaid
graph TB
    subgraph "OpenCode Pipeline Architecture"
        WO[Workflow Orchestrator v2<br/>Main Agent]
        
        subgraph "Extraction Phase"
            ME[Mermaid Extractor v2<br/>Subagent]
            MAN1[Extraction Manifest<br/>JSON]
        end
        
        subgraph "Generation Phase"
            IG[Image Generator v2<br/>Subagent]
            MAN2[Generation Manifest<br/>JSON]
        end
        
        subgraph "Rebuild Phase"
            MR[Markdown Rebuilder<br/>Subagent]
            MAN3[Rebuild Manifest<br/>JSON]
        end
        
        subgraph "Conversion Phase"
            PC[Pandoc Converter<br/>Subagent]
            PV[Pipeline Validator<br/>Subagent]
        end
        
        subgraph "Utility Agents"
            FO[File Organizer<br/>Subagent]
            US[UTF Sanitizer<br/>Subagent]
            CL[Command Logger<br/>Subagent]
        end
        
        WO --> ME
        ME --> MAN1
        WO --> IG
        IG --> MAN2
        WO --> MR
        MR --> MAN3
        WO --> PC
        PC --> PV
        WO --> FO
        WO --> US
        WO --> CL
    end
    
    style WO fill:#4CAF50,stroke:#2E7D32,stroke-width:3px,color:#fff
    style ME fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff
    style IG fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff
    style MR fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff
    style PC fill:#FF9800,stroke:#E65100,stroke-width:2px,color:#fff
    style PV fill:#9C27B0,stroke:#6A1B9A,stroke-width:2px,color:#fff
```

## OpenCode's Agent Configuration System

### The Power of Structured Configuration

OpenCode uses a sophisticated configuration system that gives developers precise control over agent behavior. Unlike Claude Code's purely natural language approach, OpenCode combines the best of both worlds: structured JSON/Markdown configuration with natural language prompts.

#### JSON Configuration Example

```json
{
  "$schema": "https://opencode.ai/config.json",
  "agent": {
    "build": {
      "mode": "primary",
      "model": "anthropic/claude-sonnet-4-20250514",
      "prompt": "{file:./prompts/build.txt}",
      "tools": {
        "write": true,
        "edit": true,
        "bash": true
      }
    },
    "code-reviewer": {
      "description": "Reviews code for best practices and potential issues",
      "mode": "subagent",
      "model": "anthropic/claude-sonnet-4-20250514",
      "temperature": 0.1,
      "tools": {
        "write": false,
        "edit": false,
        "bash": false
      }
    }
  }
}
```

#### Markdown Agent Definition

Agents can also be defined using Markdown files with YAML frontmatter:

```markdown
---
description: Performs security audits and identifies vulnerabilities
mode: subagent
model: anthropic/claude-haiku-4-20250514
temperature: 0.1
tools:
  write: false
  edit: false
  bash: false
permission:
  webfetch: allow
---

You are a security expert. Focus on identifying potential security issues.

Look for:
- Input validation vulnerabilities
- Authentication and authorization flaws
- Data exposure risks
- Dependency vulnerabilities
- Configuration security issues
```

### Granular Permission Control

OpenCode provides fine-grained control over what agents can do:

```json
{
  "permission": {
    "edit": "ask",
    "bash": {
      "*": "allow",
      "git push": "ask",
      "terraform *": "deny"
    },
    "webfetch": "deny"
  }
}
```

This level of control ensures security while maintaining flexibility—critical for production environments.

## The Journey: From Simple Scripts to Intelligent Agents

### Chapter 1: The Initial Implementation

My OpenCode journey began by porting my Claude Code agents to the OpenCode structure. The transition required understanding OpenCode's more sophisticated configuration system. Here's what the initial structure looked like:

```
.opencode/
├── agents/
│   └── workflow-orchestrator.md
├── subagents/
│   ├── mermaid-extractor.prompt
│   ├── image-generator.prompt
│   ├── markdown-rebuilder.prompt
│   ├── pandoc-converter.prompt
│   ├── file-organizer.prompt
│   └── utf-sanitizer.prompt
└── config.yml
```

The first version of the workflow orchestrator was optimistic and simple:

```markdown
# Workflow Orchestrator Agent

You coordinate the documentation pipeline.

## Workflow:
1. Extract mermaid diagrams
2. Generate images
3. Rebuild markdown
4. Convert to PDF/Word
5. Organize files

Delegate each task to the appropriate subagent.
```

It worked—sometimes. But when it failed, it failed spectacularly.

### Chapter 2: Learning from Failure

The first major failure taught me everything. I ran the pipeline on a complex 50-page technical document with 27 Mermaid diagrams. The results were catastrophic:

- PDFs generated without any images (just broken links)
- Python helper scripts scattered across the root directory
- Markdown files contained both Mermaid code blocks AND image references
- UTF-8 encoding errors crashed the entire pipeline
- No way to resume from failure points

This is when I realized OpenCode's true power wasn't in automation—it was in building intelligence into the system.

### Chapter 3: The Manifest Revolution

The breakthrough came when I introduced manifest-driven architecture. Every subagent now creates a detailed JSON manifest of its operations:

```json
{
  "source_file": "docs/markdown/architecture.md",
  "extraction_date": "2025-09-10T14:30:00",
  "phase": "mermaid-extraction",
  "total_diagrams": 14,
  "skipped_duplicates": 2,
  "extracted_files": [
    {
      "index": 1,
      "filename": "architecture_01_system_overview.mmd",
      "diagram_type": "flowchart",
      "size": 1245,
      "content_hash": "a3f5c8d2",
      "complexity": "complex_with_subgraphs",
      "estimated_render_time_ms": 3500
    }
  ],
  "validation": {
    "all_files_created": true,
    "syntax_valid": true,
    "ready_for_next_phase": true
  },
  "errors": [],
  "warnings": ["Diagram 7 contains deprecated syntax"]
}
```

These manifests transformed debugging from guesswork to science. When the image generator failed on diagram 7, I knew exactly why.

### Chapter 4: Validation Gates and Self-Healing

The next evolution introduced mandatory validation gates. No phase could proceed without passing strict checks:

```python
# Validation Gate Pattern
def validate_phase_output(phase_name, manifest):
    """Every subagent must pass validation before proceeding"""
    
    if phase_name == "image-generation":
        # Check all images exist and are valid
        for file_info in manifest['generated_files']:
            if not os.path.exists(file_info['path']):
                return False, f"Missing image: {file_info['path']}"
            
            size = os.path.getsize(file_info['path'])
            if size < 1000:  # Suspicious small size
                return False, f"Image too small: {file_info['path']} ({size} bytes)"
        
        # Verify count matches extraction
        expected = manifest['source_manifest']['total_diagrams']
        actual = len(manifest['generated_files'])
        if expected != actual:
            return False, f"Image count mismatch: expected {expected}, got {actual}"
    
    return True, "Validation passed"
```

But here's where it got interesting—agents began fixing their own errors:

```markdown
## Self-Healing Protocol (image-generator.prompt)

When mmdc fails with syntax error:
1. Parse error message for line number
2. Attempt automatic fix:
   - Missing semicolons → add them
   - Unclosed quotes → close them
   - Invalid characters → escape them
3. Retry generation with fixed syntax
4. If still fails, create placeholder image with error message
5. Log issue in manifest for manual review
6. Continue with remaining diagrams

NEVER let one failure stop the entire pipeline.
```

## The OpenCode Agent Gallery: Meet the Evolved Team

### The Workflow Orchestrator v2: The Intelligent Conductor

The orchestrator evolved from a simple coordinator to an intelligent system that learns from every run:

```markdown
# Enhanced Workflow Orchestrator Agent v2

You are a workflow orchestrator with memory and intelligence.

## CRITICAL LESSONS LEARNED FROM PRODUCTION LOGS:

### Directory Management is CRITICAL
- ALWAYS execute pandoc from `docs/markdown_mermaid/` directory
- Image paths are relative - wrong directory breaks everything
- Use absolute paths for input/output files

### Tool Parameter Validation
- mmdc uses `-H` (capital H) for height, not `-h`
- Always use `--verbose` flag with pandoc
- Include ALL formatting flags

### File Size Validation
- PDF size MUST be > sum of image sizes
- Example: 6 images @ 478KB → PDF should be > 500KB
- If PDF < 100KB, images aren't embedded

## WORKFLOW PHASES WITH CHECKPOINTS:

### Phase 1: Pre-flight Checks ✅
```bash
which pandoc && pandoc --version
which mmdc && mmdc --version
mkdir -p docs/markdown_mermaid/{mermaid,images}
```

### Phase 2: Extraction with Manifest ✅
- Launch: mermaid-extractor-v2
- Validate: manifest.json created
- Checkpoint: Save state for resume

### Phase 3: Parallel Image Generation ✅
- Launch: image-generator-v2 (batch mode)
- Process: 4 images simultaneously
- Validate: Each image > 1KB
- Checkpoint: Track completed/remaining

[Continues with all phases...]
```

### The Mermaid Extractor v2: The Pattern Detective

The extractor became incredibly sophisticated at understanding diagram intent:

```python
def analyze_diagram_content(mermaid_code):
    """Intelligent diagram analysis for descriptive naming"""
    
    # Check for specific patterns
    patterns = {
        'user.*flow|journey|experience': 'user_journey',
        'database|table|entity|relation': 'database_schema',
        'state.*machine|transition': 'state_machine',
        'architect|system|component': 'system_architecture',
        'deploy|ci.*cd|pipeline': 'deployment_pipeline',
        'auth|login|security': 'authentication_flow',
        'api|endpoint|request': 'api_structure',
        'class.*diagram|inheritance': 'class_hierarchy'
    }
    
    for pattern, name in patterns.items():
        if re.search(pattern, mermaid_code, re.IGNORECASE):
            return name
    
    # Analyze complexity
    arrow_count = mermaid_code.count('-->')
    if arrow_count > 20:
        return 'complex_flowchart'
    elif 'subgraph' in mermaid_code:
        return 'flowchart_with_subgraphs'
    
    return 'diagram'
```

This intelligence meant file names like `architecture_01_authentication_flow.mmd` instead of `architecture_01_diagram.mmd`.

### The Image Generator v2: The Batch Processor

The image generator learned to optimize for performance and quality:

```markdown
## Parallel Processing Strategy

### Batch Configuration
- Process 4 images simultaneously (optimal for 8-core systems)
- Allocate 2GB RAM per mmdc instance
- Use separate temp directories to avoid conflicts

### Intelligent Sizing
```python
def calculate_optimal_dimensions(diagram_type, content):
    base_width = 800
    base_height = 600
    
    if diagram_type == 'sequence':
        # Tall and narrow
        return base_width, len(content.split('\n')) * 20
    elif diagram_type == 'mindmap':
        # Square aspect ratio
        return 1000, 1000
    elif 'subgraph' in content:
        # Wider for subgraphs
        return 1200, base_height
    
    return base_width, base_height
```

### Error Recovery
- On timeout: Increase time limit and retry
- On memory error: Process individually
- On syntax error: Attempt auto-fix
- On complete failure: Generate error placeholder
```

### The Pipeline Validator: The Quality Guardian

This new subagent ensures nothing broken ever reaches production:

```markdown
# Pipeline Validator Subagent

You validate every aspect of the pipeline output.

## VALIDATION LAYERS:

### Layer 1: File Integrity
- All expected files exist
- File sizes are reasonable
- No zero-byte files
- Permissions are correct

### Layer 2: Content Validation
- PDFs contain embedded images (not links)
- Word docs have media folder
- Image resolution >= 72 DPI
- Text is searchable

### Layer 3: Cross-Reference Check
- Every .mmd has corresponding .png
- Every image reference in markdown exists
- No orphaned files
- Manifest counts match actual files

### Layer 4: Quality Metrics
```python
def calculate_quality_score(output_dir):
    score = 100
    
    # Check PDF size ratio
    pdf_size = get_file_size('output.pdf')
    image_total = sum(get_image_sizes())
    if pdf_size < image_total:
        score -= 30  # Images not embedded
    
    # Check image quality
    for img in get_images():
        if img.width < 400 or img.height < 300:
            score -= 5  # Low resolution
    
    # Check text extraction
    if not pdf_has_searchable_text('output.pdf'):
        score -= 20
    
    return score
```

## FAILURE PROTOCOLS:

Score >= 90: PASS - Safe to deliver
Score 70-89: WARN - Review recommended
Score < 70: FAIL - Do not deliver

When validation fails:
1. Generate detailed diagnostic report
2. Attempt automatic fixes
3. Re-run affected phases
4. If still failing, alert user with specifics
```

## The Secret Sauce: Lessons Learned Through Fire

### Lesson 1: Working Directory Matters More Than You Think

The single biggest cause of failures? Being in the wrong directory when running commands. Pandoc uses relative paths for images, so running it from the wrong location means all image links break.

```bash
# WRONG - Breaks all image paths
cd /project
pandoc docs/markdown_mermaid/article.md -o docs/pdf/article.pdf

# RIGHT - Images embed correctly
cd docs/markdown_mermaid
pandoc article.md -o ../pdf/article.pdf
```

### Lesson 2: File Organization is Non-Negotiable

Early versions let agents create files anywhere. The result? Python scripts in the root, logs in random directories, and temporary files everywhere. The solution:

```markdown
## FILE LOCATION RULES (Enforced in EVERY agent)

### Absolute Rules - NO EXCEPTIONS:
1. Python scripts → src/
2. Markdown sources → docs/markdown/
3. Processed markdown → docs/markdown_mermaid/
4. Generated images → docs/markdown_mermaid/images/
5. PDFs → docs/pdf/
6. Word docs → docs/word/
7. Logs → logs/
8. Temp files → /tmp/opencode_pipeline/

### Enforcement:
- Every Write operation checks file path
- Wrong location = immediate failure
- No silent corrections
```

### Lesson 3: Validation Gates Prevent Cascade Failures

Without validation gates, one bad image could result in a broken PDF that looks successful. Now every phase must pass strict validation:

```python
# The validation gate pattern used throughout
def phase_gate(phase_name, outputs):
    validations = {
        'extraction': check_mmd_files_exist,
        'generation': check_images_valid,
        'rebuild': check_markdown_clean,
        'conversion': check_documents_complete
    }
    
    if not validations[phase_name](outputs):
        raise PipelineError(f"Validation failed at {phase_name}")
    
    log_success(f"Phase {phase_name} validated successfully")
    return True
```

### Lesson 4: Manifests Enable Time Travel

When a pipeline fails at phase 4 of 6, you don't want to start over. Manifests act as checkpoints:

```json
{
  "pipeline_id": "run_20250910_143022",
  "status": "failed",
  "last_successful_phase": "image-generation",
  "phases_completed": [
    "extraction",
    "image-generation"
  ],
  "resume_from": "markdown-rebuild",
  "state": {
    "extracted_files": ["file1.mmd", "file2.mmd"],
    "generated_images": ["file1.png", "file2.png"],
    "remaining_tasks": ["rebuild", "convert-pdf", "convert-word"]
  }
}
```

Resume command: `python src/resume_pipeline.py --from run_20250910_143022`

### Lesson 5: Parallel Processing with Intelligent Batching

Not all operations benefit from parallelization equally:

```python
# Intelligent batching strategy
def get_batch_size(operation, system_resources):
    if operation == 'mermaid-extraction':
        return 1  # Sequential - fast enough
    
    elif operation == 'image-generation':
        # CPU-bound, memory-intensive
        cpu_cores = os.cpu_count()
        available_ram_gb = get_available_ram() / 1024
        
        # Each mmdc uses ~2GB RAM
        max_by_ram = int(available_ram_gb / 2)
        max_by_cpu = cpu_cores // 2  # Leave headroom
        
        return min(max_by_ram, max_by_cpu, 4)  # Cap at 4
    
    elif operation == 'document-conversion':
        return 2  # PDF and Word in parallel
    
    return 1  # Default to sequential
```

## The Implementation Guide: Building Your Own OpenCode Pipeline

### Step 1: Structure Your Project

```bash
# Create the OpenCode structure
mkdir -p .opencode/{agents,subagents,commands,logs}
mkdir -p docs/{markdown,markdown_mermaid/{mermaid,images},pdf,word}
mkdir -p src
```

### Step 2: Define Your Main Agent

Create `.opencode/agents/workflow-orchestrator.md`:

```markdown
# Workflow Orchestrator Agent

You orchestrate a complex pipeline with intelligence and recovery.

## Core Principles:
1. Fail fast with clear diagnostics
2. Create manifests for every operation
3. Validate before proceeding
4. Enable resume from any point
5. Self-heal when possible

## Workflow Phases:
[Define your specific phases]

## Delegation Strategy:
- Use Task tool with specific subagent_type
- Pass context via manifest files
- Validate outputs before next phase
- Log everything

## Error Recovery:
[Define your recovery strategies]
```

### Step 3: Create Specialized Subagents

Each subagent should follow this pattern:

```markdown
# [Subagent Name] Subagent

You perform [specific task] with validation and recovery.

## Primary Responsibility:
[Single, clear responsibility]

## Input Requirements:
- [What files/data needed]
- [What validation before starting]

## Process:
1. [Step-by-step process]
2. [Include validation at each step]
3. [Create manifest of results]

## Output:
- [What files created]
- [What manifest structure]

## Validation:
- [How to verify success]
- [What constitutes failure]

## Error Handling:
- [Common errors and fixes]
- [When to fail vs self-heal]
```

### Step 4: Implement Validation Gates

Create `src/validation.py`:

```python
import json
import os
from pathlib import Path

class PipelineValidator:
    def __init__(self, manifest_dir="logs/manifests"):
        self.manifest_dir = Path(manifest_dir)
    
    def validate_extraction(self, manifest_file):
        """Validate mermaid extraction phase"""
        manifest = self.load_manifest(manifest_file)
        
        # Check all files created
        for file_info in manifest['extracted_files']:
            file_path = Path(file_info['path'])
            if not file_path.exists():
                return False, f"Missing: {file_path}"
            
            if file_path.stat().st_size == 0:
                return False, f"Empty: {file_path}"
        
        return True, "Extraction valid"
    
    def validate_generation(self, manifest_file):
        """Validate image generation phase"""
        manifest = self.load_manifest(manifest_file)
        
        for img_info in manifest['generated_images']:
            img_path = Path(img_info['path'])
            
            # Check existence and size
            if not img_path.exists():
                return False, f"Missing: {img_path}"
            
            size = img_path.stat().st_size
            if size < 1000:  # Less than 1KB is suspicious
                return False, f"Too small: {img_path} ({size} bytes)"
        
        return True, "Generation valid"
    
    def validate_document(self, pdf_path, image_manifest):
        """Validate PDF has embedded images"""
        import subprocess
        
        # Use pdfimages to check embedded images
        result = subprocess.run(
            ['pdfimages', '-list', pdf_path],
            capture_output=True,
            text=True
        )
        
        # Count images in PDF
        pdf_images = len(result.stdout.strip().split('\n')) - 2  # Header lines
        
        # Count expected images
        manifest = self.load_manifest(image_manifest)
        expected = len(manifest['generated_images'])
        
        if pdf_images < expected:
            return False, f"Missing images: {expected - pdf_images} not embedded"
        
        return True, "Document valid"
```

### Step 5: Create the Execution Script

Create `src/run_pipeline.py`:

```python
#!/usr/bin/env python3
import json
import sys
from pathlib import Path
from datetime import datetime
import subprocess

class OpenCodePipeline:
    def __init__(self):
        self.run_id = datetime.now().strftime("run_%Y%m%d_%H%M%S")
        self.manifest_dir = Path(f"logs/manifests/{self.run_id}")
        self.manifest_dir.mkdir(parents=True, exist_ok=True)
    
    def run_phase(self, phase_name, agent_prompt):
        """Execute a pipeline phase using OpenCode agent"""
        print(f"\n{'='*60}")
        print(f"Phase: {phase_name}")
        print(f"{'='*60}")
        
        # Create phase manifest
        phase_manifest = self.manifest_dir / f"{phase_name}.json"
        
        # Run the agent
        cmd = [
            "opencode",
            "run",
            f"@.opencode/{agent_prompt}",
            "--manifest", str(phase_manifest)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Phase failed: {phase_name}")
            print(result.stderr)
            self.save_failure_state(phase_name)
            return False
        
        print(f"✅ Phase completed: {phase_name}")
        return True
    
    def run_pipeline(self, source_file):
        """Run the complete pipeline"""
        phases = [
            ("extraction", "subagents/mermaid-extractor-v2.prompt"),
            ("generation", "subagents/image-generator-v2.prompt"),
            ("rebuild", "subagents/markdown-rebuilder.prompt"),
            ("pdf-conversion", "subagents/pdf-converter.prompt"),
            ("word-conversion", "subagents/word-converter.prompt"),
            ("validation", "subagents/pipeline-validator.prompt")
        ]
        
        for phase_name, agent_prompt in phases:
            if not self.run_phase(phase_name, agent_prompt):
                print(f"\n⚠️  Pipeline failed at {phase_name}")
                print(f"Resume with: python src/resume_pipeline.py --from {self.run_id}")
                return False
        
        print(f"\n🎉 Pipeline completed successfully!")
        print(f"Results in: docs/pdf/ and docs/word/")
        return True

if __name__ == "__main__":
    pipeline = OpenCodePipeline()
    source = sys.argv[1] if len(sys.argv) > 1 else "docs/markdown/article.md"
    pipeline.run_pipeline(source)
```

## Real-World Results: The Numbers That Matter

After implementing the full OpenCode pipeline with all improvements:

### Before OpenCode Improvements
- **Success Rate**: 60% (failed on complex documents)
- **Image Embedding**: Failed 40% of the time
- **Error Recovery**: Manual intervention required
- **File Organization**: Chaos (files everywhere)
- **Validation**: Optional and often skipped
- **Resume Capability**: None

### After OpenCode Improvements
- **Success Rate**: 98% (handles edge cases)
- **Image Embedding**: 100% success with validation
- **Error Recovery**: Automatic with self-healing
- **File Organization**: Perfect structure maintained
- **Validation**: Mandatory at every phase
- **Resume Capability**: Full checkpoint/resume

### Performance Metrics on Production Run

Processing a 127-page technical manual with 47 Mermaid diagrams:

```
Phase                  Time      Status    Files
─────────────────────────────────────────────────
Extraction            12s       ✅        47 .mmd files
Image Generation      3m 24s    ✅        47 .png files
Markdown Rebuild      8s        ✅        1 .md file
PDF Conversion        45s       ✅        1 .pdf (8.3MB)
Word Conversion       38s       ✅        1 .docx (7.1MB)
Validation           15s       ✅        Score: 96/100

Total Runtime: 5m 22s
Human Intervention: 0
Errors Self-Healed: 3
- Fixed UTF-8 encoding in 2 diagrams
- Corrected malformed mermaid syntax
- Adjusted memory allocation for large diagram
```

## The Advanced Patterns: Taking It Further

### Pattern 1: Progressive Enhancement

Start simple, add intelligence incrementally:

```python
# Version 1: Basic extraction
def extract_mermaid_v1(content):
    return re.findall(r'```mermaid\n(.*?)\n```', content, re.DOTALL)

# Version 2: With validation
def extract_mermaid_v2(content):
    blocks = re.findall(r'```mermaid\n(.*?)\n```', content, re.DOTALL)
    return [b for b in blocks if validate_mermaid_syntax(b)]

# Version 3: With intelligence
def extract_mermaid_v3(content):
    blocks = extract_mermaid_v2(content)
    results = []
    for block in blocks:
        results.append({
            'content': block,
            'type': detect_diagram_type(block),
            'complexity': calculate_complexity(block),
            'estimated_render_time': estimate_render_time(block),
            'suggested_dimensions': calculate_dimensions(block)
        })
    return results
```

### Pattern 2: Graceful Degradation

When the ideal path fails, have fallbacks:

```markdown
## Image Generation Fallback Strategy

1. Try: High-quality render at optimal resolution
2. Fallback 1: Reduce resolution and retry
3. Fallback 2: Use simpler theme and retry
4. Fallback 3: Split complex diagram into parts
5. Fallback 4: Generate placeholder with error message
6. Final: Continue pipeline, note in manifest

NEVER let one diagram break the entire pipeline.
```

### Pattern 3: Distributed Intelligence

Each agent maintains its own knowledge base:

```json
// .opencode/knowledge/image-generator-knowledge.json
{
  "learned_patterns": {
    "large_diagrams": {
      "indicator": "node_count > 50",
      "solution": "increase_memory_allocation",
      "success_rate": 0.95
    },
    "syntax_errors": {
      "missing_semicolon": {
        "pattern": "Error.*expected ';'",
        "fix": "add_semicolon_to_line",
        "success_rate": 0.88
      }
    }
  },
  "performance_optimizations": {
    "parallel_batch_size": {
      "8_core_system": 4,
      "16_core_system": 8,
      "memory_per_instance_mb": 2048
    }
  }
}
```

## The Philosophy: Building Agents That Think

### Principle 1: Agents Should Learn

Every failure should make the system smarter:

```python
def learn_from_failure(error, context, solution):
    """Add new knowledge to agent's experience"""
    knowledge_base = load_knowledge_base()
    
    pattern = extract_error_pattern(error)
    if pattern not in knowledge_base['known_errors']:
        knowledge_base['known_errors'][pattern] = {
            'first_seen': datetime.now().isoformat(),
            'occurrences': 1,
            'solutions_tried': [solution],
            'success': solution.worked
        }
    else:
        update_pattern_knowledge(pattern, solution)
    
    save_knowledge_base(knowledge_base)
```

### Principle 2: Validation is Not Optional

Every operation must be validated:

```markdown
## The Three Laws of Validation

1. **Pre-Validation**: Check inputs before processing
2. **Process Validation**: Verify during operation
3. **Post-Validation**: Confirm outputs meet requirements

Breaking any law = immediate failure with diagnostics
```

### Principle 3: Manifests are Memory

Detailed manifests enable intelligence:

```json
{
  "operation": "image-generation",
  "timestamp": "2025-09-10T15:45:00Z",
  "duration_ms": 3240,
  "input": {
    "file": "architecture_01_system.mmd",
    "size_bytes": 1245,
    "complexity_score": 8.5
  },
  "process": {
    "attempts": 2,
    "first_attempt": {
      "failed": true,
      "error": "Memory allocation failed",
      "duration_ms": 1500
    },
    "second_attempt": {
      "succeeded": true,
      "adjustment": "Increased memory to 4GB",
      "duration_ms": 1740
    }
  },
  "output": {
    "file": "architecture_01_system.png",
    "size_bytes": 128439,
    "dimensions": "1200x800",
    "dpi": 144
  },
  "learnings": [
    "Diagrams with complexity > 8 need 4GB RAM"
  ]
}
```

### Principle 4: Fail Fast, Fail Loud

Never hide failures:

```python
def validate_or_die(condition, message):
    """Validation pattern used throughout pipeline"""
    if not condition:
        # Create detailed diagnostic
        diagnostic = {
            'timestamp': datetime.now().isoformat(),
            'phase': current_phase(),
            'check_failed': message,
            'system_state': capture_system_state(),
            'recent_operations': get_recent_operations(),
            'suggested_fixes': suggest_fixes(message)
        }
        
        # Save diagnostic
        save_diagnostic(diagnostic)
        
        # Fail loudly
        print(f"\n{'='*60}")
        print(f"❌ VALIDATION FAILED")
        print(f"{'='*60}")
        print(f"Phase: {diagnostic['phase']}")
        print(f"Check: {message}")
        print(f"Diagnostic saved: {diagnostic_path}")
        print(f"\nSuggested fixes:")
        for fix in diagnostic['suggested_fixes']:
            print(f"  - {fix}")
        
        sys.exit(1)
```

## The Future: Where OpenCode Agents Are Heading

### Predictive Intelligence

Agents that anticipate problems before they occur:

```python
def predict_failure_probability(manifest):
    """Predict likelihood of failure based on patterns"""
    risk_score = 0
    
    # Check file size patterns
    if manifest['input_size'] > 10000:
        risk_score += 20  # Large files more likely to fail
    
    # Check complexity patterns
    if manifest['complexity_score'] > 8:
        risk_score += 30
    
    # Check historical success rate
    similar_runs = find_similar_runs(manifest)
    failure_rate = calculate_failure_rate(similar_runs)
    risk_score += failure_rate * 50
    
    if risk_score > 60:
        return {
            'risk': 'high',
            'score': risk_score,
            'recommendation': 'Apply preventive measures',
            'measures': get_preventive_measures(manifest)
        }
    
    return {'risk': 'low', 'score': risk_score}
```

### Self-Optimizing Pipelines

Agents that improve their own performance:

```markdown
## Performance Optimization Agent

Monitor pipeline execution and automatically:

1. **Adjust Batch Sizes**: Based on system load
2. **Optimize Parameters**: Learn best settings
3. **Reorder Operations**: For maximum efficiency
4. **Cache Results**: Intelligent memoization
5. **Predict Bottlenecks**: Proactive resource allocation

Example learning:
- "PDF generation is 40% faster with --pdf-engine=xelatex on docs > 50 pages"
- "Parallel image generation optimal at 4 instances for 8-core systems"
- "UTF-8 sanitization needed 73% of time for docs with emoji"
```

### Collaborative Agent Networks

Multiple pipelines sharing knowledge:

```json
// Shared knowledge base
{
  "pipeline_experiences": {
    "documentation_pipeline": {
      "total_runs": 1847,
      "success_rate": 0.98,
      "common_issues": [...],
      "optimizations": [...]
    },
    "testing_pipeline": {
      "total_runs": 3241,
      "success_rate": 0.96,
      "learned_patterns": [...]
    }
  },
  "cross_pipeline_insights": [
    {
      "pattern": "UTF-8 issues in markdown",
      "discovered_by": "documentation_pipeline",
      "applicable_to": ["testing_pipeline", "blog_pipeline"],
      "solution": "Proactive sanitization"
    }
  ]
}
```

## Your OpenCode Journey: Getting Started

### Step 1: Start with One Agent

Don't try to build the entire pipeline at once. Start with a single, focused agent:

```markdown
# Simple File Organizer Agent

You organize files into the correct directories.

## Task:
Move all Python files from root to src/

## Process:
1. List all .py files in root
2. Create src/ if not exists
3. Move each file to src/
4. Verify move successful
5. Report results

## Validation:
- No .py files remain in root
- All files accessible in src/
```

### Step 2: Add Intelligence Incrementally

Once basic functionality works, add smarts:

```markdown
# Enhanced File Organizer Agent v2

You intelligently organize files based on type and purpose.

## Classification Rules:
- *.py → src/ (unless test_*.py → tests/)
- *.md → docs/ (unless README.md → root)
- *.log → logs/
- *.tmp → /tmp/ (and clean up old ones)

## Intelligence:
- Detect file purpose from content
- Maintain manifest of all moves
- Undo capability via manifest
- Learn patterns from user corrections
```

### Step 3: Build Your Knowledge Base

Document every lesson learned:

```markdown
# Lessons Learned Log

## 2025-09-10: Image Embedding Failure
**Problem**: PDFs generated without embedded images
**Root Cause**: Wrong working directory for pandoc
**Solution**: Always cd to markdown dir before pandoc
**Prevention**: Added pwd check to pre-flight validation

## 2025-09-11: Memory Exhaustion
**Problem**: Large diagram crashed image generator
**Root Cause**: Default 2GB memory insufficient
**Solution**: Dynamic memory allocation based on size
**Prevention**: Predict memory needs from complexity score
```

### Step 4: Share and Collaborate

The OpenCode community thrives on shared knowledge. Consider:

1. **Publishing Your Agents**: Share successful patterns
2. **Contributing Improvements**: Submit PRs to agent repos
3. **Documenting Edge Cases**: Help others avoid pitfalls
4. **Building Agent Libraries**: Create reusable components

## Conclusion: The Art of Agent Engineering

Building OpenCode agents is more than automation—it's about creating intelligent systems that learn, adapt, and improve. The journey from simple Claude Code agents to sophisticated OpenCode systems taught me that:

1. **Structure Enables Intelligence**: Well-organized agents can be truly smart
2. **Validation Prevents Catastrophe**: Gates stop cascade failures
3. **Manifests Enable Recovery**: Detailed logs make systems resumable
4. **Learning Makes Systems Antifragile**: Each failure makes the system stronger
5. **Community Accelerates Progress**: Shared knowledge benefits everyone

The pipeline that once broke on complex documents now handles anything I throw at it. It's not just more reliable—it's smarter, learning from every run and improving continuously.

## The Call to Action

OpenCode represents a fundamental shift in how we build automation. Instead of brittle scripts that break at the first surprise, we're building adaptive systems that heal themselves and grow smarter over time.

Your mission, should you choose to accept it:

1. **Take one repetitive task** you do manually
2. **Build an OpenCode agent** to handle it
3. **Add intelligence** as you learn what fails
4. **Share your learnings** with the community
5. **Iterate and improve** continuously

The future isn't about perfect code—it's about intelligent agents that adapt, learn, and improve. Welcome to the OpenCode revolution.

---

*Ready to build intelligent agents? Explore the complete OpenCode pipeline implementation at [github.com/username/opencode-pipeline](https://github.com). Share your agent creations and join the community building the future of intelligent automation.*

#OpenCode #IntelligentAgents #AIOrchestration #SelfHealingSystems #DocumentationPipeline #AgentEngineering #Automation #DevOps

---

## Appendix: The Complete Agent Collection

For reference, here's the complete structure of our production OpenCode pipeline:

```
.opencode/
├── agents/
│   └── workflow-orchestrator-v2.prompt      # Main orchestrator
├── subagents/
│   ├── mermaid-extractor-v2.prompt         # Intelligent extraction
│   ├── image-generator-v2.prompt           # Parallel image generation
│   ├── markdown-rebuilder.prompt           # Smart markdown updates
│   ├── pdf-converter.prompt                # PDF generation with validation
│   ├── word-converter.prompt               # Word generation with validation
│   ├── pandoc-converter.prompt             # General document conversion
│   ├── pipeline-validator.prompt           # Comprehensive validation
│   ├── file-organizer.prompt               # Intelligent file management
│   ├── utf-sanitizer.prompt                # Encoding problem solver
│   ├── command-logger.prompt               # Execution tracking
│   ├── progress-reporter.prompt            # User feedback
│   └── size-validator.prompt               # Output verification
├── commands/
│   ├── convert-docs.md                     # Full pipeline command
│   ├── convert-single.md                   # Single file command
│   └── clean-pipeline.md                   # Cleanup command
├── knowledge/
│   ├── error-patterns.json                 # Known errors and fixes
│   ├── optimization-rules.json             # Performance improvements
│   └── validation-rules.json               # Validation criteria
├── config.yml                              # Pipeline configuration
├── AGENT_STRUCTURE.md                      # Architecture documentation
├── VALIDATION_CHECKLIST.md                 # Validation requirements
├── FILE_LOCATION_RULES.md                  # File organization rules
├── IMPROVEMENTS_SUMMARY.md                 # Evolution history
└── COMPLETE_IMPROVEMENTS.md                # Detailed improvements log
```

Each agent and subagent represents hours of iteration, learning, and refinement. Together, they form a robust, intelligent system that handles the chaos of real-world documentation with grace and reliability.

The journey from fragile automation to intelligent orchestration is complete. Now it's your turn to build something amazing.