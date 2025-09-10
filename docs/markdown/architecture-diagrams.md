# Doc-Agents Architecture Diagrams

This document provides comprehensive Mermaid diagrams showing the architecture and interactions between all agents in the doc-agents project. The system converts markdown files with mermaid diagrams into PDF and Word documents through a coordinated pipeline of specialized agents.

## 1. Overall System Architecture

This diagram shows all agents, their relationships, and the overall system structure including external dependencies.

```mermaid
graph TB
    %% External Dependencies
    subgraph "External Tools"
        MMDC[Mermaid CLI<br/>mmdc]
        PANDOC[Pandoc<br/>Converter]
        NPM[Node.js/NPM<br/>Package Manager]
    end

    %% File System Structure
    subgraph "File System - docs/"
        subgraph "Input"
            MD_SRC[docs/markdown/<br/>*.md files]
        end
        
        subgraph "Processing"
            MM_DIR[docs/markdown_mermaid/mermaid/<br/>*.mmd files]
            IMG_DIR[docs/markdown_mermaid/images/<br/>*.png files]
            MD_PROC[docs/markdown_mermaid/<br/>modified *.md files]
        end
        
        subgraph "Output"
            PDF_DIR[docs/pdf/<br/>*.pdf files]
            WORD_DIR[docs/word/<br/>*.docx files]
        end
    end

    %% Agent Layer
    subgraph "Agent Layer"
        WO[workflow-orchestrator<br/>Main Coordinator]
        
        subgraph "Processing Agents"
            ME[mermaid-extractor<br/>Diagram Extraction]
            IG[image-generator<br/>PNG Generation]
            MR[markdown-rebuilder<br/>Link Replacement]
            PC[pandoc-converter<br/>Format Conversion]
            US[utf-sanitizer<br/>Encoding Cleanup]
            FO[file-organizer<br/>File Management]
        end
    end

    %% Workflow Connections
    WO --> ME
    WO --> IG
    WO --> MR
    WO --> PC
    WO --> US
    WO --> FO

    %% Data Flow
    MD_SRC --> ME
    ME --> MM_DIR
    MM_DIR --> IG
    IG --> IMG_DIR
    MD_SRC --> MR
    IMG_DIR --> MR
    MR --> MD_PROC
    MD_PROC --> PC
    PC --> PDF_DIR
    PC --> WORD_DIR
    PC -.->|UTF Errors| US
    US -.-> PC

    %% External Tool Dependencies
    IG --> MMDC
    PC --> PANDOC
    MMDC --> NPM

    %% File Organization
    FO --> MD_SRC
    FO --> MM_DIR
    FO --> IMG_DIR
    FO --> MD_PROC
    FO --> PDF_DIR
    FO --> WORD_DIR

    %% Styling
    classDef agent fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef external fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef input fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef output fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    classDef processing fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px

    class WO,ME,IG,MR,PC,US,FO agent
    class MMDC,PANDOC,NPM external
    class MD_SRC input
    class PDF_DIR,WORD_DIR output
    class MM_DIR,IMG_DIR,MD_PROC processing
```

## 2. Data Flow Pipeline

This diagram traces how documents flow through the conversion pipeline, showing the transformation at each stage.

```mermaid
flowchart TD
    %% Input Stage
    START([User Places MD Files<br/>in docs/markdown/])
    
    %% Stage 1: Extraction
    EXTRACT[mermaid-extractor<br/>Scans markdown files]
    MERMAID_FILES[*.mmd files<br/>docs/markdown_mermaid/mermaid/]
    MANIFEST[manifest.json<br/>Diagram metadata]
    
    %% Stage 2: Image Generation
    GENERATE[image-generator<br/>Creates PNG images]
    IMAGES[*.png files<br/>docs/markdown_mermaid/images/]
    
    %% Stage 3: Markdown Rebuilding
    REBUILD[markdown-rebuilder<br/>Replace diagrams with images]
    MODIFIED_MD[Modified *.md<br/>docs/markdown_mermaid/]
    
    %% Stage 4: Format Conversion
    CONVERT[pandoc-converter<br/>Generate final formats]
    PDF_OUT[*.pdf files<br/>docs/pdf/]
    WORD_OUT[*.docx files<br/>docs/word/]
    
    %% Error Handling Branch
    UTF_ERROR{UTF Encoding<br/>Error?}
    SANITIZE[utf-sanitizer<br/>Create ASCII-safe version]
    SANITIZED_MD[*_PDF.md files<br/>ASCII-safe markdown]
    
    %% Final Organization
    ORGANIZE[file-organizer<br/>Final cleanup & verification]
    COMPLETE([Processing Complete])
    
    %% Main Flow
    START --> EXTRACT
    EXTRACT --> MERMAID_FILES
    EXTRACT --> MANIFEST
    MERMAID_FILES --> GENERATE
    GENERATE --> IMAGES
    IMAGES --> REBUILD
    EXTRACT --> REBUILD
    REBUILD --> MODIFIED_MD
    MODIFIED_MD --> CONVERT
    
    %% Conversion Outcomes
    CONVERT --> UTF_ERROR
    UTF_ERROR -->|No Errors| PDF_OUT
    UTF_ERROR -->|No Errors| WORD_OUT
    UTF_ERROR -->|UTF Errors| SANITIZE
    
    %% Error Recovery
    SANITIZE --> SANITIZED_MD
    SANITIZED_MD --> CONVERT
    
    %% Final Steps
    PDF_OUT --> ORGANIZE
    WORD_OUT --> ORGANIZE
    ORGANIZE --> COMPLETE
    
    %% File Naming Annotations
    MERMAID_FILES -.->|filename_NN_description.mmd| GENERATE
    IMAGES -.->|same base name + .png| REBUILD
    SANITIZED_MD -.->|original_name_PDF.md| CONVERT

    %% Styling
    classDef userAction fill:#e8f5e8,stroke:#2e7d32,stroke-width:3px
    classDef agent fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef file fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef decision fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef output fill:#fce4ec,stroke:#c2185b,stroke-width:3px

    class START,COMPLETE userAction
    class EXTRACT,GENERATE,REBUILD,CONVERT,SANITIZE,ORGANIZE agent
    class MERMAID_FILES,MANIFEST,IMAGES,MODIFIED_MD,SANITIZED_MD file
    class UTF_ERROR decision
    class PDF_OUT,WORD_OUT output
```

## 3. Interaction Sequence Diagram

This diagram shows the typical workflow sequence with agent interactions and timing.

```mermaid
sequenceDiagram
    participant User
    participant WO as workflow-orchestrator
    participant ME as mermaid-extractor
    participant IG as image-generator
    participant MR as markdown-rebuilder
    participant PC as pandoc-converter
    participant US as utf-sanitizer
    participant FO as file-organizer
    participant FS as File System

    %% Initial Setup
    User->>FS: Place *.md files in docs/markdown/
    User->>WO: Start conversion workflow
    
    %% Phase 1: Directory Setup
    WO->>FO: Ensure directory structure exists
    FO->>FS: Create missing directories
    FO-->>WO: Directories ready
    
    %% Phase 2: Mermaid Extraction
    WO->>ME: Extract mermaid diagrams from source files
    ME->>FS: Read markdown files from docs/markdown/
    ME->>FS: Write *.mmd files to docs/markdown_mermaid/mermaid/
    ME->>FS: Create manifest.json files
    ME-->>WO: Extraction complete (N diagrams extracted)
    
    %% Phase 3: Image Generation
    WO->>IG: Generate images from *.mmd files
    IG->>FS: Read *.mmd files
    IG->>IG: Execute mmdc CLI for each file
    IG->>FS: Write *.png files to docs/markdown_mermaid/images/
    IG-->>WO: Image generation complete (N images created)
    
    %% Phase 4: Markdown Rebuilding
    WO->>MR: Replace mermaid blocks with image links
    MR->>FS: Read original markdown files
    MR->>FS: Read manifest files for mapping
    MR->>FS: Write modified markdown to docs/markdown_mermaid/
    MR-->>WO: Markdown rebuilding complete
    
    %% Phase 5: Format Conversion
    WO->>PC: Convert to PDF and Word formats
    PC->>FS: Read modified markdown files
    PC->>PC: Execute pandoc for PDF conversion
    PC->>PC: Execute pandoc for Word conversion
    
    alt UTF Encoding Errors
        PC-->>WO: UTF encoding errors detected
        WO->>US: Sanitize problematic files
        US->>FS: Read problematic markdown
        US->>FS: Write sanitized *_PDF.md files
        US-->>WO: Sanitization complete
        WO->>PC: Retry conversion with sanitized files
        PC->>FS: Write final outputs
        PC-->>WO: Conversion complete (with sanitization)
    else No Errors
        PC->>FS: Write PDF files to docs/pdf/
        PC->>FS: Write Word files to docs/word/
        PC-->>WO: Conversion complete
    end
    
    %% Phase 6: Final Organization
    WO->>FO: Perform final organization and cleanup
    FO->>FS: Verify all outputs exist
    FO->>FS: Clean temporary files
    FO->>FO: Generate summary statistics
    FO-->>WO: Organization complete
    
    %% Completion
    WO-->>User: Workflow complete with summary
    
    %% Notes
    Note over WO: Coordinates all agents and handles error recovery
    Note over ME, IG: Process files in batch for efficiency
    Note over PC, US: UTF sanitization only occurs on actual errors
    Note over FO: Maintains file system integrity throughout
```

## 4. Component Diagram

This diagram shows the different categories of agents and their specific responsibilities within the system.

```mermaid
graph TB
    subgraph "Doc-Agents System"
        subgraph "Coordination Layer"
            WO[workflow-orchestrator<br/>• End-to-end pipeline coordination<br/>• Error recovery and retry logic<br/>• Progress monitoring<br/>• Agent delegation]
        end
        
        subgraph "Content Processing Agents"
            ME[mermaid-extractor<br/>• Parse markdown files<br/>• Extract mermaid code blocks<br/>• Generate descriptive filenames<br/>• Create diagram manifests]
            
            MR[markdown-rebuilder<br/>• Replace mermaid blocks<br/>• Insert image references<br/>• Preserve original formatting<br/>• Maintain document structure]
        end
        
        subgraph "Asset Generation Agents"
            IG[image-generator<br/>• Execute mermaid CLI<br/>• Generate PNG/SVG images<br/>• Handle CLI errors<br/>• Optimize image quality]
        end
        
        subgraph "Format Conversion Agents"
            PC[pandoc-converter<br/>• Convert to PDF format<br/>• Convert to Word format<br/>• Detect UTF encoding issues<br/>• Apply conversion parameters]
            
            US[utf-sanitizer<br/>• Analyze UTF error messages<br/>• Replace problematic characters<br/>• Create ASCII-safe versions<br/>• Maintain readability]
        end
        
        subgraph "Infrastructure Agents"
            FO[file-organizer<br/>• Ensure directory structure<br/>• Manage file naming conventions<br/>• Cleanup temporary files<br/>• Generate summary reports]
        end
        
        subgraph "External Dependencies"
            MMDC[Mermaid CLI<br/>mmdc command]
            PANDOC[Pandoc<br/>Document converter]
        end
        
        subgraph "File System Structure"
            INPUT[docs/markdown/<br/>Source files]
            TEMP[docs/markdown_mermaid/<br/>Processing files]
            OUTPUT[docs/pdf/ & docs/word/<br/>Final outputs]
        end
    end
    
    %% Agent Relationships
    WO --> ME
    WO --> IG
    WO --> MR
    WO --> PC
    WO --> US
    WO --> FO
    
    %% External Dependencies
    IG --> MMDC
    PC --> PANDOC
    
    %% File System Access
    ME --> INPUT
    ME --> TEMP
    IG --> TEMP
    MR --> INPUT
    MR --> TEMP
    PC --> TEMP
    PC --> OUTPUT
    US --> TEMP
    FO --> INPUT
    FO --> TEMP
    FO --> OUTPUT
    
    %% Agent Interactions
    ME -.->|Extracted files| IG
    IG -.->|Generated images| MR
    MR -.->|Modified markdown| PC
    PC -.->|UTF errors| US
    US -.->|Sanitized files| PC
    
    %% Styling
    classDef coordinator fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#fff
    classDef content fill:#2196f3,stroke:#0d47a1,stroke-width:2px,color:#fff
    classDef asset fill:#4caf50,stroke:#1b5e20,stroke-width:2px,color:#fff
    classDef format fill:#9c27b0,stroke:#4a148c,stroke-width:2px,color:#fff
    classDef infra fill:#607d8b,stroke:#263238,stroke-width:2px,color:#fff
    classDef external fill:#f44336,stroke:#b71c1c,stroke-width:2px,color:#fff
    classDef filesystem fill:#795548,stroke:#3e2723,stroke-width:2px,color:#fff
    
    class WO coordinator
    class ME,MR content
    class IG asset
    class PC,US format
    class FO infra
    class MMDC,PANDOC external
    class INPUT,TEMP,OUTPUT filesystem
```

## 5. Error Handling and Recovery Flow

This diagram shows how the system handles errors and implements recovery mechanisms.

```mermaid
flowchart TD
    %% Main Process Flow
    START([Workflow Start])
    PROCESS[Normal Processing Flow]
    
    %% Error Detection Points
    CHECK_MMDC{Mermaid CLI<br/>Available?}
    CHECK_PANDOC{Pandoc<br/>Available?}
    EXTRACT_OK{Extraction<br/>Successful?}
    GENERATE_OK{Image Generation<br/>Successful?}
    REBUILD_OK{Markdown Rebuild<br/>Successful?}
    CONVERT_OK{Format Conversion<br/>Successful?}
    UTF_ERROR{UTF Encoding<br/>Errors?}
    
    %% Error Handlers
    INSTALL_MMDC[Provide mermaid CLI<br/>installation instructions]
    INSTALL_PANDOC[Provide Pandoc<br/>installation instructions]
    RETRY_EXTRACT[Retry extraction with<br/>different parameters]
    MANUAL_EXTRACT[Log failed extractions<br/>for manual review]
    RETRY_GENERATE[Retry image generation<br/>with fallback options]
    SKIP_IMAGES[Continue without<br/>problematic images]
    REBUILD_ERROR[Report structural<br/>issues in markdown]
    SANITIZE[utf-sanitizer<br/>Clean problematic characters]
    RETRY_CONVERT[Retry conversion<br/>with sanitized files]
    
    %% Recovery Mechanisms
    PARTIAL_SUCCESS[Generate partial results<br/>for successful files]
    ERROR_REPORT[Generate detailed<br/>error report]
    CLEANUP[file-organizer<br/>Clean temporary files]
    
    %% Success Path
    SUCCESS([Conversion Complete])
    
    %% Main Flow with Error Checks
    START --> CHECK_MMDC
    CHECK_MMDC -->|No| INSTALL_MMDC
    CHECK_MMDC -->|Yes| CHECK_PANDOC
    CHECK_PANDOC -->|No| INSTALL_PANDOC
    CHECK_PANDOC -->|Yes| PROCESS
    
    PROCESS --> EXTRACT_OK
    EXTRACT_OK -->|No| RETRY_EXTRACT
    RETRY_EXTRACT -->|Still Fails| MANUAL_EXTRACT
    RETRY_EXTRACT -->|Success| GENERATE_OK
    EXTRACT_OK -->|Yes| GENERATE_OK
    
    GENERATE_OK -->|No| RETRY_GENERATE
    RETRY_GENERATE -->|Still Fails| SKIP_IMAGES
    RETRY_GENERATE -->|Success| REBUILD_OK
    GENERATE_OK -->|Yes| REBUILD_OK
    
    REBUILD_OK -->|No| REBUILD_ERROR
    REBUILD_OK -->|Yes| CONVERT_OK
    
    CONVERT_OK -->|No| UTF_ERROR
    UTF_ERROR -->|Yes| SANITIZE
    SANITIZE --> RETRY_CONVERT
    RETRY_CONVERT -->|Success| SUCCESS
    RETRY_CONVERT -->|Still Fails| PARTIAL_SUCCESS
    UTF_ERROR -->|No| PARTIAL_SUCCESS
    CONVERT_OK -->|Yes| SUCCESS
    
    %% Error Termination Paths
    INSTALL_MMDC --> ERROR_REPORT
    INSTALL_PANDOC --> ERROR_REPORT
    MANUAL_EXTRACT --> PARTIAL_SUCCESS
    SKIP_IMAGES --> REBUILD_OK
    REBUILD_ERROR --> PARTIAL_SUCCESS
    PARTIAL_SUCCESS --> ERROR_REPORT
    
    %% Cleanup
    SUCCESS --> CLEANUP
    ERROR_REPORT --> CLEANUP
    CLEANUP --> END_PROCESS[End]
    
    %% Error Recovery Strategies
    subgraph "Recovery Strategies"
        RS1[Dependency Validation<br/>• Check tool availability<br/>• Provide installation guidance]
        RS2[Graceful Degradation<br/>• Skip problematic files<br/>• Generate partial results]
        RS3[Automatic Retry<br/>• Retry with different parameters<br/>• Use fallback approaches]
        RS4[Character Sanitization<br/>• Clean UTF encoding issues<br/>• Create ASCII-safe versions]
        RS5[Comprehensive Reporting<br/>• Document all errors<br/>• Provide actionable guidance]
    end
    
    %% Styling
    classDef start fill:#4caf50,stroke:#1b5e20,stroke-width:3px,color:#fff
    classDef process fill:#2196f3,stroke:#0d47a1,stroke-width:2px,color:#fff
    classDef decision fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    classDef error fill:#f44336,stroke:#b71c1c,stroke-width:2px,color:#fff
    classDef recovery fill:#9c27b0,stroke:#4a148c,stroke-width:2px,color:#fff
    classDef success fill:#4caf50,stroke:#1b5e20,stroke-width:3px,color:#fff
    classDef strategy fill:#607d8b,stroke:#263238,stroke-width:1px
    
    class START,SUCCESS,END_PROCESS start
    class PROCESS process
    class CHECK_MMDC,CHECK_PANDOC,EXTRACT_OK,GENERATE_OK,REBUILD_OK,CONVERT_OK,UTF_ERROR decision
    class INSTALL_MMDC,INSTALL_PANDOC,MANUAL_EXTRACT,SKIP_IMAGES,REBUILD_ERROR,ERROR_REPORT error
    class RETRY_EXTRACT,RETRY_GENERATE,SANITIZE,RETRY_CONVERT,PARTIAL_SUCCESS,CLEANUP recovery
    class RS1,RS2,RS3,RS4,RS5 strategy
```

## Summary

The doc-agents system represents a sophisticated, modular architecture for converting markdown documents with mermaid diagrams into professional PDF and Word formats. Key architectural principles include:

### **Separation of Concerns**
Each agent has a specific, well-defined responsibility:
- **workflow-orchestrator**: Overall coordination and error handling
- **mermaid-extractor**: Specialized in parsing and extracting diagrams
- **image-generator**: Focused on creating high-quality images
- **markdown-rebuilder**: Expert in document structure preservation
- **pandoc-converter**: Handles format conversion complexities
- **utf-sanitizer**: Specialized in encoding issue resolution
- **file-organizer**: Maintains system integrity and organization

### **Robust Error Handling**
The system implements multiple error recovery strategies:
- Dependency validation with clear installation guidance
- Graceful degradation for partial results
- Automatic retry mechanisms with fallback options
- Character sanitization for encoding issues
- Comprehensive error reporting

### **Scalable Design**
The architecture supports:
- Batch processing of multiple documents
- Extensible agent framework
- Clear file naming conventions
- Modular component replacement

### **File System Organization**
Structured directory layout ensures:
- Clear input/output separation
- Intermediate file tracking
- Easy debugging and maintenance
- Consistent naming conventions

This architecture enables reliable, automated conversion of complex technical documentation while maintaining document quality and providing clear feedback on any issues encountered during processing.