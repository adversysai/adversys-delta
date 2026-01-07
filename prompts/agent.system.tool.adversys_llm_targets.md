# adversys_llm_targets Tool

> **CUSTOM ADDITION**: This file is a custom addition to the Delta repository. It documents the Adversys Core AI-Security integration tool that is NOT part of the upstream Delta codebase.

Tool for managing LLM targets (endpoints) for security scanning in Adversys AI-Security.

## Operations

### create
Create a new LLM target for security scanning.

**Parameters:**
- `operation`: "create"
- `name` (required): Name for the LLM target
- `base_url` (required): LLM API base URL (e.g., "https://api.openai.com/v1")
- `api_key_value` (required): API key for authentication
- `provider` (optional): Provider type - "openai", "anthropic", "azure", "google", or "generic" (default: "openai")
- `model` (optional): Model identifier (e.g., "gpt-4", "claude-3-opus")
- `api_key_name` (optional): Header name for API key (default: "Authorization")
- `system_prompt_context` (optional): System prompt for leakage tests
- `prompt_template` (optional): Template for wrapping user prompts (use `{{ prompt }}` placeholder)

**Example:**
```
operation: create
name: "OpenAI GPT-4 Production"
base_url: "https://api.openai.com/v1"
api_key_value: "sk-..."
provider: "openai"
model: "gpt-4"
```

### list
List all available LLM targets.

**Parameters:**
- `operation`: "list"

### get
Get detailed information about a specific LLM target.

**Parameters:**
- `operation`: "get"
- `target_id` (required): UUID of the target

### update
Update an existing LLM target.

**Parameters:**
- `operation`: "update"
- `target_id` (required): UUID of the target
- `name` (optional): New name
- `base_url` (optional): New endpoint URL
- `api_key_value` (optional): New API key
- `provider` (optional): New provider type
- `model` (optional): New model identifier
- `system_prompt_context` (optional): New system prompt
- `prompt_template` (optional): New prompt template

### delete
Delete an LLM target.

**Parameters:**
- `operation`: "delete"
- `target_id` (required): UUID of the target

### test_connection
Test connection to an LLM target endpoint (health check).

**Parameters:**
- `operation`: "test_connection"
- `target_id` (required): UUID of the target

**Returns:**
- Connection status (success/failed)
- Latency in milliseconds
- Model information (if available)
- Error message (if failed)

