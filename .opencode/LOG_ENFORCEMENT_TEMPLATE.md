# Log Enforcement Template for All Subagents

## MANDATORY LOG FILE CREATION

### First Action - NO EXCEPTIONS
```bash
# THIS MUST BE YOUR FIRST ACTION
mkdir -p logs
LOG_FILE="logs/[subagent_name]_$(date +%Y%m%d_%H%M%S).md"
echo "# [Subagent Name] Log - $(date)" > "$LOG_FILE"
echo "Started: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "Working Directory: $(pwd)" >> "$LOG_FILE"
echo "User: $(whoami)" >> "$LOG_FILE"
echo "====================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
```

### Log Every Command
```bash
# Before EVERY command, log it
echo "### Operation: [description]" >> "$LOG_FILE"
echo "**Timestamp:** $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "**PWD:** $(pwd)" >> "$LOG_FILE"
echo "**Command:** [exact command]" >> "$LOG_FILE"

# Run the command and capture output
OUTPUT=$([command] 2>&1)
EXIT_CODE=$?

# Log results
echo "**Exit Code:** $EXIT_CODE" >> "$LOG_FILE"
echo "**Output:**" >> "$LOG_FILE"
echo '```' >> "$LOG_FILE"
echo "$OUTPUT" >> "$LOG_FILE"
echo '```' >> "$LOG_FILE"
echo "---" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
```

### Final Log Entry
```bash
echo "### Task Completed" >> "$LOG_FILE"
echo "**Ended:** $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "**Total Operations:** [count]" >> "$LOG_FILE"
echo "**Status:** SUCCESS/FAILED" >> "$LOG_FILE"
```

## MANDATORY JSON RESPONSE FIELDS

Every subagent MUST include these fields in their JSON response:

```json
{
  "status": "SUCCESS/FAILED",
  "log_file_path": "logs/exact_filename.md",  // MANDATORY - exact path
  "log_file_exists": true,  // MANDATORY - verified with: test -f "$LOG_FILE"
  "log_file_size": "45KB",  // MANDATORY - from: ls -lh "$LOG_FILE"
  "log_entries_count": 42,  // MANDATORY - from: grep -c "### Operation" "$LOG_FILE"
  "log_validation": {
    "has_timestamps": true,
    "has_commands": true,
    "has_outputs": true,
    "has_exit_codes": true
  },
  // ... other subagent-specific fields ...
}
```

## VALIDATION CHECKS

The workflow orchestrator will:
1. Check for `log_file_path` in response
2. Verify file exists: `test -f [log_file_path]`
3. Check file size: `stat -f%z [log_file_path]` (must be > 1000 bytes)
4. Read and append to master log
5. FAIL if any check fails

## FAILURE CONDITIONS

Subagent task FAILS if:
- No log file created
- Log file path not returned in JSON
- Log file is empty or too small (< 1KB)
- Log file missing required fields (timestamps, commands, outputs)
- Commands not logged with their outputs

## Example Implementation

```python
import subprocess
import json
import os
from datetime import datetime

class SubagentLogger:
    def __init__(self, name):
        self.name = name
        self.log_file = f"logs/{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        self.entries_count = 0
        self._create_log()
    
    def _create_log(self):
        os.makedirs("logs", exist_ok=True)
        with open(self.log_file, 'w') as f:
            f.write(f"# {self.name} Log\n")
            f.write(f"Started: {datetime.now()}\n")
            f.write(f"PWD: {os.getcwd()}\n\n")
    
    def log_command(self, description, command):
        self.entries_count += 1
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        
        with open(self.log_file, 'a') as f:
            f.write(f"### Operation: {description}\n")
            f.write(f"**Timestamp:** {datetime.now()}\n")
            f.write(f"**Command:** `{command}`\n")
            f.write(f"**Exit Code:** {result.returncode}\n")
            f.write(f"**Output:**\n```\n{result.stdout}\n```\n")
            if result.stderr:
                f.write(f"**Errors:**\n```\n{result.stderr}\n```\n")
            f.write("---\n\n")
        
        return result
    
    def get_response(self, status="SUCCESS", **kwargs):
        file_size = os.path.getsize(self.log_file)
        return {
            "status": status,
            "log_file_path": self.log_file,
            "log_file_exists": os.path.exists(self.log_file),
            "log_file_size": f"{file_size/1024:.1f}KB",
            "log_entries_count": self.entries_count,
            **kwargs
        }
```

## ENFORCEMENT

- Workflow orchestrator MUST reject any subagent response without proper logging
- Subagents MUST create logs before any other action
- All commands MUST be logged with full details
- Log files MUST be persistent and readable