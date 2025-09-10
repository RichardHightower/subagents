# OpenCode Document Pipeline Validation Checklist

## 🚨 MANDATORY VALIDATION GATES 🚨

This checklist MUST be followed by all agents in the documentation pipeline. Failure to validate will result in broken outputs.

## Stage 1: Mermaid Extraction Validation
- [ ] Count mermaid blocks in source: `grep -c "^\`\`\`mermaid" docs/markdown/*.md`
- [ ] Verify .mmd files created: `ls -la docs/markdown_mermaid/mermaid/*.mmd | wc -l`
- [ ] Confirm count matches: extracted_files == total_mermaid_blocks
- [ ] **GATE**: Do not proceed if counts don't match

## Stage 2: Image Generation Validation
- [ ] Count .mmd files: `ls docs/markdown_mermaid/mermaid/*.mmd | wc -l`
- [ ] Count generated PNGs: `ls docs/markdown_mermaid/images/*.png | wc -l`
- [ ] Verify image sizes > 0: `ls -la docs/markdown_mermaid/images/*.png`
- [ ] **GATE**: Accept 80%+ success rate, document failures

## Stage 3: Markdown Rebuild Validation
- [ ] For EACH file, verify mermaid blocks are REPLACED not duplicated
- [ ] Check no file has both `\`\`\`mermaid` AND `![](images/...)` for same content
- [ ] Count image refs: `grep -c "!\[.*\](images/" docs/markdown_mermaid/*.md`
- [ ] Verify: image_refs == successfully_generated_pngs
- [ ] **GATE**: No duplicate content allowed

## Stage 4: Path Resolution Validation
- [ ] Choose ONE method:
  - [ ] Method A: Convert all image paths to absolute paths
  - [ ] Method B: Run pandoc from directory containing images folder
- [ ] Verify chosen method is consistently applied
- [ ] Test with one file first before bulk conversion
- [ ] **GATE**: Images must be findable by pandoc

## Stage 5: PDF Conversion Validation
For EACH PDF generated:
- [ ] Check file size matches image count expectations:
  - 0 images: 10-60KB
  - 1-2 images: >80KB
  - 3-5 images: >200KB
  - 6+ images: >400KB
- [ ] Run: `pdfimages -list output.pdf | grep -c image`
- [ ] Verify: pdf_image_count == markdown_image_refs
- [ ] **GATE**: REJECT if images missing, DO NOT DELIVER

## Stage 6: Word Conversion Validation
For EACH DOCX generated:
- [ ] Check file size matches image count expectations
- [ ] Run: `unzip -l output.docx | grep -c "word/media"`
- [ ] Verify: docx_image_count == markdown_image_refs
- [ ] **GATE**: REJECT if images missing, DO NOT DELIVER

## Common Failure Points & Fixes

### Problem: Images not embedding in PDF/Word
**Diagnosis Commands:**
```bash
# Check if pandoc can find images
pandoc --version
pwd  # Verify working directory
ls docs/markdown_mermaid/images/  # Verify images exist
grep "!\[" docs/markdown_mermaid/example.md  # Check image syntax
```

**Fix Options:**
1. Use absolute paths in markdown
2. Run pandoc from correct directory with --resource-path
3. Create symlinks to images in working directory

### Problem: Both mermaid code and images appear
**Diagnosis:**
```bash
# Check for duplicates
grep -A5 -B5 "^\`\`\`mermaid" docs/markdown_mermaid/file.md
```

**Fix:**
- Markdown rebuilder must REPLACE blocks, not append images
- Use proper regex to match entire block including backticks

### Problem: Image count mismatch
**Diagnosis:**
```bash
# Compare counts at each stage
echo "Source blocks: $(grep -c '^\`\`\`mermaid' docs/markdown/*.md)"
echo "Extracted: $(ls docs/markdown_mermaid/mermaid/*.mmd | wc -l)"
echo "Generated: $(ls docs/markdown_mermaid/images/*.png | wc -l)"
echo "Referenced: $(grep -c '!\[.*\](images/' docs/markdown_mermaid/*.md)"
```

**Fix:**
- Check for mermaid syntax errors preventing generation
- Verify image naming convention matches references

## Validation Report Template

Each agent should report:
```json
{
  "stage": "conversion",
  "validation_passed": true/false,
  "checks": {
    "image_count_match": true/false,
    "file_size_appropriate": true/false,
    "images_embedded": true/false
  },
  "metrics": {
    "expected_images": 10,
    "found_images": 10,
    "file_size_kb": 450
  },
  "action": "PROCEED" or "STOP_AND_FIX"
}
```

## Golden Rule
**Better to fail fast with clear errors than deliver broken documents.**

If validation fails:
1. STOP immediately
2. Report the exact failure point
3. Provide diagnostic commands output
4. Suggest specific fixes
5. DO NOT proceed until fixed