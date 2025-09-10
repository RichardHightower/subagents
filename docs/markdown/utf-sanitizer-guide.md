
# UTF-8 Sanitizer Agent Guide

## Overview

The UTF-8 Sanitizer Agent is a specialized error recovery component designed to create ASCII-safe versions of markdown files when Pandoc encounters UTF encoding errors. This reactive agent operates as a safety net in documentation pipelines, ensuring that document conversion can proceed even when non-ASCII characters cause compatibility issues.

## Purpose of UTF-8 Character Sanitization

### Core Mission

The UTF-8 Sanitizer serves as an essential fallback mechanism in documentation workflows, addressing a critical challenge in cross-platform document generation:

- **Error Recovery**: Enables document conversion to continue when UTF-8 characters block Pandoc processing
- **Compatibility Assurance**: Ensures documents can be processed on systems with limited character encoding support
- **Readability Preservation**: Maintains document comprehension while replacing problematic characters
- **Workflow Continuity**: Prevents documentation pipeline failures due to encoding issues

### Business Value

- **Pipeline Reliability**: Prevents complete workflow failures due to character encoding
- **Legacy System Support**: Enables documentation processing on older systems
- **International Content Handling**: Manages documents with mixed character sets
- **Automated Recovery**: Reduces manual intervention in encoding issues

## Character Detection and Replacement Strategies

### Detection Methodology

#### Character Scanning Process

```python
# Conceptual detection algorithm
def detect_problematic_characters(content):
    """
    Identifies non-ASCII characters that may cause Pandoc issues
    """
    problematic_chars = []
    
    for line_num, line in enumerate(content.splitlines(), 1):
        for char_pos, char in enumerate(line):
            if ord(char) > 127:  # Non-ASCII character
                problematic_chars.append({
                    'character': char,
                    'unicode': f'U+{ord(char):04X}',
                    'line': line_num,
                    'position': char_pos,
                    'context': line[max(0, char_pos-10):char_pos+10]
                })
    
    return problematic_chars
```

#### Error Pattern Recognition

The agent recognizes specific Pandoc error patterns:

```bash
# Common Pandoc UTF-8 error messages
"Package inputenc Error: Unicode character" 
"Invalid UTF-8 stream"
"Character not allowed in PDF strings"
"Missing character: There is no <char> in font"
```

### Replacement Strategy

#### Intelligent Substitution Logic

1. **Context-Aware Replacement**: Considers surrounding text for appropriate substitutions
2. **Semantic Preservation**: Maintains meaning when replacing symbols
3. **Format Retention**: Preserves markdown formatting during replacement
4. **Minimal Intervention**: Only replaces characters causing actual errors

#### Replacement Priority System

```markdown
Priority 1: Direct ASCII Equivalents
- Smart quotes → straight quotes
- Special dashes → standard hyphens

Priority 2: Semantic Equivalents
- Mathematical symbols → ASCII representations
- Currency symbols → ISO codes

Priority 3: Visual Approximations
- Arrows → ASCII art arrows
- Bullets → asterisks

Priority 4: Descriptive Replacements
- Complex symbols → text descriptions
- Emojis → text equivalents
```

## Common UTF-8 Issues and ASCII Alternatives

### Typography Characters

#### Smart Quotes and Apostrophes

| UTF-8 Character | Unicode | ASCII Replacement | Usage Context |
|-----------------|---------|-------------------|---------------|
| " | U+201C | " | Opening double quote |
| " | U+201D | " | Closing double quote |
| ' | U+2018 | ' | Opening single quote |
| ' | U+2019 | ' | Closing single quote/apostrophe |
| „ | U+201E | " | German opening quote |
| ‚ | U+201A | ' | Single low quote |

#### Dashes and Hyphens

| UTF-8 Character | Unicode | ASCII Replacement | Usage Context |
|-----------------|---------|-------------------|---------------|
| — | U+2014 | --- | Em dash (long dash) |
| – | U+2013 | -- | En dash (medium dash) |
| − | U+2212 | - | Minus sign |
| ‐ | U+2010 | - | Hyphen |
| ­ | U+00AD | | Soft hyphen (remove) |

### Mathematical and Scientific Symbols

#### Comparison Operators

| UTF-8 Character | Unicode | ASCII Replacement | Mathematical Meaning |
|-----------------|---------|-------------------|---------------------|
| ≤ | U+2264 | <= | Less than or equal |
| ≥ | U+2265 | >= | Greater than or equal |
| ≠ | U+2260 | != | Not equal |
| ≈ | U+2248 | ~ | Approximately equal |
| ≡ | U+2261 | === | Identical to |
| ∞ | U+221E | inf | Infinity |

#### Arithmetic Operators

| UTF-8 Character | Unicode | ASCII Replacement | Operation |
|-----------------|---------|-------------------|-----------|
| × | U+00D7 | x | Multiplication |
| ÷ | U+00F7 | / | Division |
| ± | U+00B1 | +/- | Plus or minus |
| ∑ | U+2211 | SUM | Summation |
| ∏ | U+220F | PROD | Product |
| √ | U+221A | sqrt() | Square root |

### Special Spaces and Formatting

#### Whitespace Characters

| UTF-8 Character | Unicode | ASCII Replacement | Description |
|-----------------|---------|-------------------|-------------|
| ` ` | U+00A0 | ` ` | Non-breaking space → regular space |
| ` ` | U+2009 | ` ` | Thin space → regular space |
| ` ` | U+200B | | Zero-width space → remove |
| ` ` | U+2003 | ` ` | Em space → regular space |
| ` ` | U+2002 | ` ` | En space → regular space |
| `　` | U+3000 | ` ` | Ideographic space → regular space |

### Directional Indicators

#### Arrows

| UTF-8 Character | Unicode | ASCII Replacement | Direction |
|-----------------|---------|-------------------|-----------|
| → | U+2192 | -> | Right arrow |
| ← | U+2190 | <- | Left arrow |
| ↑ | U+2191 | ^ | Up arrow |
| ↓ | U+2193 | v | Down arrow |
| ↔ | U+2194 | <-> | Left-right arrow |
| ⇒ | U+21D2 | => | Implies |
| ⇐ | U+21D0 | <= | Is implied by |
| ⇔ | U+21D4 | <=> | If and only if |

### Currency and Commercial Symbols

#### Currency Symbols

| UTF-8 Character | Unicode | ASCII Replacement | Currency |
|-----------------|---------|-------------------|----------|
| € | U+20AC | EUR | Euro |
| £ | U+00A3 | GBP | British Pound |
| ¥ | U+00A5 | JPY | Japanese Yen |
| $ | U+0024 | $ | Dollar (already ASCII) |
| ¢ | U+00A2 | c | Cent |
| ₹ | U+20B9 | INR | Indian Rupee |
| ₽ | U+20BD | RUB | Russian Ruble |

#### Legal and Commercial

| UTF-8 Character | Unicode | ASCII Replacement | Meaning |
|-----------------|---------|-------------------|---------|
| © | U+00A9 | (c) | Copyright |
| ® | U+00AE | (r) | Registered |
| ™ | U+2122 | (tm) | Trademark |
| § | U+00A7 | Sec. | Section |
| ¶ | U+00B6 | P | Paragraph |
| † | U+2020 | [*] | Dagger/footnote |
| ‡ | U+2021 | [**] | Double dagger |

### Punctuation and Typography

#### Special Punctuation

| UTF-8 Character | Unicode | ASCII Replacement | Usage |
|-----------------|---------|-------------------|-------|
| … | U+2026 | ... | Ellipsis |
| • | U+2022 | * | Bullet point |
| · | U+00B7 | . | Middle dot |
| ° | U+00B0 | deg | Degree symbol |
| « | U+00AB | << | Left guillemet |
| » | U+00BB | >> | Right guillemet |

## When and How the Agent is Triggered

### Activation Conditions

#### Primary Triggers

1. **Pandoc Conversion Failure**
   ```bash
   # Error pattern that triggers sanitization
   pandoc: Error producing PDF
   ! Package inputenc Error: Unicode character ™ (U+2122)
   ```

2. **Explicit Request from pandoc-converter**
   ```markdown
   pandoc-converter → "UTF-8 error detected" → utf-sanitizer
   ```

3. **Workflow Orchestrator Directive**
   ```markdown
   workflow-orchestrator → "Sanitize for compatibility" → utf-sanitizer
   ```

### Trigger Workflow

```mermaid
graph TD
    A[Pandoc Conversion Attempt] --> B{Success?}
    B -->|Yes| C[Continue Normal Flow]
    B -->|No| D[Analyze Error]
    D --> E{UTF-8 Error?}
    E -->|No| F[Other Error Handling]
    E -->|Yes| G[Trigger UTF-Sanitizer]
    G --> H[Create Sanitized Version]
    H --> I[Retry Conversion]
    I --> J{Success?}
    J -->|Yes| K[Use Sanitized Output]
    J -->|No| L[Report Failure]
```

### Non-Triggering Scenarios

The agent does NOT activate for:
- Successful Pandoc conversions
- Non-UTF-8 related errors
- Preventive sanitization (only reactive)
- Files already in ASCII format

## Sanitization Process and Quality Checks

### Step-by-Step Sanitization Process

#### Phase 1: Analysis

```python
def analyze_file(filepath):
    """
    Initial analysis phase
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Detect all non-ASCII characters
    non_ascii = detect_non_ascii(content)
    
    # Categorize by replacement type
    replacements = categorize_replacements(non_ascii)
    
    # Generate replacement plan
    plan = create_replacement_plan(replacements)
    
    return plan
```

#### Phase 2: Replacement

```python
def apply_replacements(content, replacement_plan):
    """
    Apply character replacements
    """
    sanitized = content
    replacement_log = []
    
    for original, replacement in replacement_plan:
        count = sanitized.count(original)
        sanitized = sanitized.replace(original, replacement)
        replacement_log.append({
            'original': original,
            'replacement': replacement,
            'count': count
        })
    
    return sanitized, replacement_log
```

#### Phase 3: Validation

```python
def validate_sanitization(sanitized_content):
    """
    Ensure sanitization quality
    """
    checks = {
        'ascii_compliant': is_pure_ascii(sanitized_content),
        'markdown_valid': validate_markdown_syntax(sanitized_content),
        'readable': assess_readability(sanitized_content),
        'pandoc_compatible': test_pandoc_processing(sanitized_content)
    }
    
    return all(checks.values()), checks
```

### Quality Assurance Checks

#### Pre-Sanitization Validation

```markdown
1. File Integrity Check
   - Verify file is readable
   - Confirm UTF-8 encoding
   - Check file size limits

2. Content Analysis
   - Identify all non-ASCII characters
   - Count occurrences
   - Map to replacement strategy

3. Impact Assessment
   - Estimate readability impact
   - Check for code blocks (preserve)
   - Identify critical content areas
```

#### Post-Sanitization Verification

```markdown
1. ASCII Compliance
   - Verify no characters > 127
   - Confirm all replacements applied
   - Check for missed characters

2. Markdown Integrity
   - Validate markdown syntax
   - Check link integrity
   - Verify code block preservation

3. Readability Assessment
   - Compare word count
   - Check sentence structure
   - Verify semantic preservation

4. Pandoc Compatibility
   - Test with Pandoc dry-run
   - Verify no encoding errors
   - Check output generation
```

### File Naming and Organization

#### Naming Convention

```bash
# Original file
docs/markdown_mermaid/architecture.md

# Sanitized version
docs/markdown_mermaid/architecture_PDF.md

# Multiple sanitization levels (if needed)
docs/markdown_mermaid/architecture_PDF_strict.md
```

#### Directory Structure

```
docs/
├── markdown_mermaid/
│   ├── original.md           # Original with UTF-8
│   ├── original_PDF.md       # Sanitized for PDF
│   └── sanitization.log      # Replacement log
```

## Integration with Error Recovery Workflows

### Pipeline Integration

#### Error Recovery Flow

```mermaid
sequenceDiagram
    participant PC as Pandoc Converter
    participant US as UTF Sanitizer
    participant FO as File Organizer
    participant WO as Workflow Orchestrator
    
    PC->>PC: Attempt conversion
    PC->>PC: Detect UTF-8 error
    PC->>US: Request sanitization
    US->>US: Analyze file
    US->>US: Apply replacements
    US->>US: Validate output
    US->>PC: Return sanitized file
    PC->>PC: Retry conversion
    PC->>WO: Report success/failure
    WO->>FO: Organize outputs
```

#### Coordination with Other Agents

```markdown
1. Pandoc Converter
   - Detects UTF-8 errors
   - Triggers sanitization
   - Retries with sanitized file

2. Workflow Orchestrator
   - Monitors sanitization need
   - Coordinates retry attempts
   - Reports final status

3. File Organizer
   - Manages sanitized versions
   - Maintains file relationships
   - Cleans temporary files
```

### Error Handling Strategies

#### Cascading Fallback Approach

```markdown
Level 1: Minimal Sanitization
- Replace only reported problematic characters
- Preserve as much UTF-8 as possible
- Quick retry attempt

Level 2: Standard Sanitization
- Replace all common problematic UTF-8
- Use standard ASCII mappings
- Broader compatibility

Level 3: Strict ASCII
- Convert ALL non-ASCII to ASCII
- Maximum compatibility
- Last resort option
```

#### Error Reporting

```json
{
  "sanitization_report": {
    "original_file": "document.md",
    "sanitized_file": "document_PDF.md",
    "timestamp": "2024-01-21T10:30:00Z",
    "trigger": "pandoc_utf8_error",
    "replacements": {
      "total_characters_replaced": 47,
      "unique_characters": 12,
      "breakdown": [
        {"char": """, "unicode": "U+201C", "replacement": "\"", "count": 8},
        {"char": """, "unicode": "U+201D", "replacement": "\"", "count": 8},
        {"char": "—", "unicode": "U+2014", "replacement": "---", "count": 3}
      ]
    },
    "validation": {
      "ascii_compliant": true,
      "markdown_valid": true,
      "pandoc_compatible": true
    },
    "outcome": "success"
  }
}
```

## Best Practices and Recommendations

### Preventive Measures

#### Source File Preparation

```markdown
1. Use ASCII-first authoring when possible
2. Configure editors for ASCII quotes
3. Use markdown syntax for special characters
4. Test with Pandoc during writing
```

#### Editor Configuration

```bash
# VS Code settings.json
{
  "editor.unicodeHighlight.ambiguousCharacters": true,
  "editor.unicodeHighlight.invisibleCharacters": true,
  "files.encoding": "utf8"
}

# Vim configuration
set encoding=utf-8
set fileencoding=utf-8
```

### Sanitization Guidelines

#### Minimal Intervention Principle

```markdown
DO:
- Replace only characters causing errors
- Preserve document structure
- Maintain readability
- Document all changes

DON'T:
- Over-sanitize functional UTF-8
- Modify code blocks
- Change URLs or paths
- Alter technical identifiers
```

#### Context Preservation

```markdown
Good Replacement:
"Hello" → "Hello"  (preserves quote meaning)

Poor Replacement:
"Hello" → Hello    (loses quote indication)

Better Alternative:
"Hello" → "Hello"  (maintains quotation)
```

### Performance Optimization

#### Efficient Processing

```python
# Optimized replacement using translation tables
def fast_sanitize(content):
    # Build translation table once
    translation_table = str.maketrans({
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '—': '---',
        '–': '--',
        '…': '...',
        # ... more mappings
    })
    
    # Apply all replacements in single pass
    return content.translate(translation_table)
```

#### Memory Management

```python
# Stream processing for large files
def sanitize_large_file(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as infile:
        with open(output_path, 'w', encoding='ascii', errors='replace') as outfile:
            for line in infile:
                sanitized_line = sanitize_line(line)
                outfile.write(sanitized_line)
```

### Testing and Validation

#### Test Suite Components

```markdown
1. Character Coverage Tests
   - All mapped characters
   - Edge cases
   - Combined characters

2. Document Structure Tests
   - Markdown formatting
   - Code block preservation
   - Link integrity

3. Pandoc Compatibility Tests
   - PDF generation
   - Word generation
   - HTML generation

4. Regression Tests
   - Previously problematic documents
   - Known error scenarios
   - Performance benchmarks
```

## Troubleshooting

### Common Issues

#### Issue: Over-Sanitization

```markdown
Symptom: Document loses formatting or meaning
Cause: Too aggressive replacement strategy
Solution: Use minimal sanitization level first
Prevention: Test with sample content before full sanitization
```

#### Issue: Persistent Pandoc Errors

```markdown
Symptom: Errors continue after sanitization
Cause: Non-UTF-8 related issue
Solution: Check for LaTeX syntax errors, missing dependencies
Prevention: Validate it's actually a UTF-8 issue first
```

#### Issue: Performance Degradation

```markdown
Symptom: Sanitization takes excessive time
Cause: Large files or inefficient replacement
Solution: Use streaming processing, optimize replacement logic
Prevention: Implement size checks and chunked processing
```

### Debug Logging

```python
# Enable detailed logging
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('utf_sanitizer')

def sanitize_with_logging(content):
    logger.info(f"Starting sanitization of {len(content)} characters")
    
    for char in problematic_chars:
        logger.debug(f"Replacing {char} (U+{ord(char):04X})")
    
    logger.info(f"Sanitization complete: {replacements_made} replacements")
```

## Advanced Configuration

### Custom Replacement Mappings

```yaml
# custom_mappings.yaml
replacements:
  typography:
    U+201C: '"'    # Custom quote style
    U+2014: ' -- ' # Spaced em dash
  mathematical:
    U+2248: '≈'    # Keep approximation symbol
    U+221E: '∞'    # Keep infinity symbol
  preserve:
    - U+03B1       # Keep Greek alpha
    - U+03B2       # Keep Greek beta
```

### Conditional Sanitization

```python
def context_aware_sanitize(content, context):
    """
    Apply different sanitization based on context
    """
    if context == 'technical':
        # Preserve more symbols for technical docs
        return technical_sanitize(content)
    elif context == 'literary':
        # Focus on typography for literary content
        return literary_sanitize(content)
    else:
        # Standard sanitization
        return standard_sanitize(content)
```

## Conclusion

The UTF-8 Sanitizer Agent provides a critical safety net for documentation pipelines, ensuring that character encoding issues don't derail the entire conversion process. Its intelligent, reactive approach minimizes intervention while maximizing compatibility.

Key benefits include:
- **Reactive Recovery**: Only activates when truly needed
- **Intelligent Replacement**: Context-aware character substitution
- **Quality Preservation**: Maintains document readability and structure
- **Pipeline Integration**: Seamless coordination with other agents
- **Comprehensive Mapping**: Extensive character replacement database

By following the best practices and understanding the sanitization process, teams can ensure robust documentation workflows that gracefully handle international content and character encoding challenges while maintaining document quality and readability.