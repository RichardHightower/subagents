#!/bin/bash

# ============================================================================
# OpenCode Documentation Pipeline Cleanup Script
# ============================================================================
# Purpose: Remove all generated files to allow fresh testing of agents
# Usage: ./bin/cleanup.sh [--all | --docs | --python | --temp]
# ============================================================================

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Script configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Default to cleaning everything
CLEAN_ALL=true
CLEAN_DOCS=false
CLEAN_PYTHON=false
CLEAN_TEMP=false

# Parse command line arguments
if [ $# -gt 0 ]; then
    CLEAN_ALL=false
    case "$1" in
        --all)
            CLEAN_ALL=true
            ;;
        --docs)
            CLEAN_DOCS=true
            ;;
        --python)
            CLEAN_PYTHON=true
            ;;
        --temp)
            CLEAN_TEMP=true
            ;;
        --help|-h)
            echo "Usage: $0 [--all | --docs | --python | --temp]"
            echo "  --all     Clean everything (default)"
            echo "  --docs    Clean only generated documents"
            echo "  --python  Clean only generated Python scripts"
            echo "  --temp    Clean only temporary files"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
fi

# Change to project root
cd "$PROJECT_ROOT"

echo -e "${CYAN}╔══════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║     🧹 OpenCode Pipeline Cleanup Script      ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════╝${NC}"
echo ""

# Function to safely remove files/directories
safe_remove() {
    local path=$1
    local description=$2
    
    if [ -e "$path" ]; then
        rm -rf "$path"
        echo -e "  ${GREEN}✓${NC} Removed: $description"
        return 0
    else
        echo -e "  ${YELLOW}○${NC} Skipped: $description (not found)"
        return 1
    fi
}

# Function to clean directory contents but keep directory
clean_directory() {
    local dir=$1
    local description=$2
    
    if [ -d "$dir" ]; then
        local count=$(find "$dir" -type f 2>/dev/null | wc -l)
        if [ $count -gt 0 ]; then
            rm -rf "$dir"/*
            echo -e "  ${GREEN}✓${NC} Cleaned: $description ($count files removed)"
        else
            echo -e "  ${YELLOW}○${NC} Skipped: $description (already empty)"
        fi
    else
        echo -e "  ${YELLOW}○${NC} Skipped: $description (directory not found)"
    fi
}

# Track statistics
TOTAL_REMOVED=0
TOTAL_SKIPPED=0

# Clean documentation outputs
clean_docs() {
    echo -e "${BLUE}📄 Cleaning documentation outputs...${NC}"
    
    clean_directory "docs/pdf" "PDF documents"
    clean_directory "docs/word" "Word documents"
    
    echo ""
    echo -e "${BLUE}📝 Cleaning intermediate markdown files...${NC}"
    
    # Clean intermediate markdown directories
    for dir in markdown_mermaid markdown_mermaid_clean markdown_mermaid_fixed markdown_final; do
        safe_remove "docs/$dir" "$dir directory"
    done
    
    echo ""
    echo -e "${BLUE}🎨 Cleaning mermaid files...${NC}"
    
    # Recreate mermaid directories
    mkdir -p docs/markdown_mermaid/mermaid
    mkdir -p docs/markdown_mermaid/images
    echo -e "  ${GREEN}✓${NC} Recreated mermaid directories"
}

# Clean Python scripts
clean_python() {
    echo -e "${BLUE}🐍 Cleaning generated Python scripts...${NC}"
    
    # Clean ALL Python files in src/ directory
    local py_count=0
    for file in src/*.py; do
        if [ -f "$file" ]; then
            safe_remove "$file" "$(basename $file)"
            ((py_count++))
        fi
    done
    
    if [ $py_count -eq 0 ]; then
        echo -e "  ${YELLOW}○${NC} No Python files in src/"
    else
        echo -e "  ${GREEN}✓${NC} Removed $py_count Python files from src/"
    fi
    
    echo ""
    echo -e "${BLUE}🗑️  Cleaning Python files in root (should not exist)...${NC}"
    
    # Clean any Python files in root
    local root_py_count=0
    for file in *.py; do
        if [ -f "$file" ]; then
            safe_remove "$file" "Root: $file"
            ((root_py_count++))
        fi
    done
    
    if [ $root_py_count -eq 0 ]; then
        echo -e "  ${GREEN}✓${NC} No Python files in root (good!)"
    fi
}

# Clean temporary and generated files
clean_temp() {
    echo -e "${BLUE}📊 Cleaning JSON/manifest files...${NC}"
    
    # Clean JSON files in various locations
    local json_files=(
        "docs/markdown_mermaid/*.json"
        "docs/*.json"
        "docs/workflow_summary.json"
        "docs/fixed_conversion_summary.json"
        "docs/final_conversion_summary.json"
        "docs/extraction_summary.json"
        "docs/pdf/conversion_report.json"
        "mermaid_generation_results.json"
        "mermaid-config.json"
        "extraction_summary.json"
        "generation_summary.json"
        "conversion_summary.json"
        "workflow_summary.json"
    )
    
    for pattern in "${json_files[@]}"; do
        for file in $pattern; do
            if [ -f "$file" ]; then
                safe_remove "$file" "$(basename $file)"
            fi
        done
    done
    
    echo ""
    echo -e "${BLUE}📝 Cleaning logs directory...${NC}"
    
    # Clean logs directory completely
    safe_remove "logs" "logs directory"
    
    echo ""
    echo -e "${BLUE}🎨 Cleaning .mmd files in root...${NC}"
    
    # Clean any .mmd files in root directory
    local mmd_count=0
    for file in *.mmd; do
        if [ -f "$file" ]; then
            safe_remove "$file" "Root: $file"
            ((mmd_count++))
        fi
    done
    
    if [ $mmd_count -eq 0 ]; then
        echo -e "  ${YELLOW}○${NC} No .mmd files in root"
    fi
    
    echo ""
    echo -e "${BLUE}🔧 Cleaning temporary files...${NC}"
    
    # Clean temp files
    local temp_patterns=(
        "*.tmp"
        "*.log"
        "*.bak"
        "*.swp"
        ".DS_Store"
        "test.png"
        "test.pdf"
        "test.docx"
        "test.md"
    )
    
    for pattern in "${temp_patterns[@]}"; do
        for file in $pattern; do
            if [ -f "$file" ]; then
                safe_remove "$file" "$file"
            fi
        done
    done
}

# Main cleanup execution
echo -e "${CYAN}Starting cleanup...${NC}"
echo ""

if [ "$CLEAN_ALL" = true ] || [ "$CLEAN_DOCS" = true ]; then
    clean_docs
    echo ""
fi

if [ "$CLEAN_ALL" = true ] || [ "$CLEAN_PYTHON" = true ]; then
    clean_python
    echo ""
fi

if [ "$CLEAN_ALL" = true ] || [ "$CLEAN_TEMP" = true ]; then
    clean_temp
    echo ""
fi

# Recreate directory structure
echo -e "${BLUE}📁 Ensuring directory structure...${NC}"
mkdir -p docs/pdf
mkdir -p docs/word
mkdir -p docs/markdown_mermaid/mermaid
mkdir -p docs/markdown_mermaid/images
mkdir -p src
mkdir -p bin
mkdir -p logs
echo -e "  ${GREEN}✓${NC} Directory structure ready"

# Final summary
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║            ✅ Cleanup Complete!              ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}The following have been preserved:${NC}"
echo "  • Source markdown files in docs/markdown/"
echo "  • Agent configurations in .opencode/"
echo "  • Project documentation (AGENTS.md, CLAUDE.md)"
echo "  • Cleanup script in bin/"
echo ""

# Show what to do next
echo -e "${CYAN}Ready for fresh agent testing!${NC}"
echo ""
echo "To run the pipeline again:"
echo -e "  ${YELLOW}run @.opencode/agents/workflow-orchestrator.md${NC}"
echo ""
echo "To clean specific areas:"
echo -e "  ${YELLOW}./bin/cleanup.sh --docs${NC}    # Clean only documents"
echo -e "  ${YELLOW}./bin/cleanup.sh --python${NC}  # Clean only Python scripts"
echo -e "  ${YELLOW}./bin/cleanup.sh --temp${NC}    # Clean only temp files"