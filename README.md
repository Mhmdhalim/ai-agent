# AI Coding Agent

A Python-based AI coding assistant that analyzes local software projects using large language models, structured function calling, and controlled filesystem access.

## Features

- LLM integration through the OpenRouter API.
- Autonomous multi-step agent loop.
- Structured tool and function calling.
- Project directory exploration.
- Source code reading and analysis.
- Permission-controlled file writing.
- Interactive conversation and single-prompt CLI modes.
- Strict argument validation using Pydantic.
- Conversation history management.
- Token usage tracking.
- Configurable iteration and tool-call limits.
- API error handling and request timeouts.
- Configurable logging and verbose mode.
- Experimental Docker-based execution sandbox.
- Automated unit and integration tests.
- GitHub Actions CI and Ruff code quality checks.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| OpenAI SDK | LLM communication |
| OpenRouter | Model provider |
| Pydantic | Argument validation |
| argparse | Command-line interface |
| Docker | Experimental execution isolation |
| pytest | Automated testing |
| pytest-cov | Code coverage |
| Ruff | Linting and formatting |
| GitHub Actions | Continuous integration |

## Architecture

```text
User
  |
  v
CLI Interface
  |
  v
Agent Loop
  |
  +---------> LLM / OpenRouter API
  |                   |
  |              Tool Requests
  |                   |
  v                   v
Function Dispatcher
  |
  v
Argument Validation
  |
  v
Permission Checks
  |
  v
Filesystem Tools
  |
  v
Tool Results
  |
  v
Agent Loop
  |
  v
Final Response
```

## Project Structure

```text
ai-agent/
├── .github/workflows/
│   └── ci.yml
├── functions/
│   ├── get_files_info.py
│   ├── get_file_content.py
│   ├── write_file.py
│   └── run_python_file.py
├── tests/
├── calculator/
├── main.py
├── cli.py
├── llm.py
├── config.py
├── models.py
├── schemas.py
├── prompts.py
├── logger.py
├── permissions.py
├── call_function.py
├── sandbox.py
├── sandbox_output.py
├── Dockerfile.sandbox
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Mhmdhalim/ai-agent.git
cd ai-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```bash
cp .env.example .env
```

Add your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_api_key_here
```

Get an API key from https://openrouter.ai/

Never commit your real API key to version control.

## Usage

### Interactive Mode

```bash
python main.py
```

### Single Prompt

```bash
python main.py --prompt "Explain the project structure"
```

### Verbose Mode

```bash
python main.py --prompt "Analyze main.py" --verbose
```

### Custom Iteration Limit

```bash
python main.py --prompt "Review the project" --max-iterations 5
```

### Help

```bash
python main.py --help
```

## Example

The following output illustrates a typical interaction:

```text
You: What does the main.py file do?

AI: The main.py file contains the entry point
of the calculator application.

You: Explain the project structure.

AI: The project contains Python source files
that implement the calculator functionality.

You: exit

Goodbye
```

## Available Tools

| Tool | Description | Default Status |
|---|---|---|
| get_files_info | List project files and directories | Enabled |
| get_file_content | Read source files | Enabled |
| write_file | Create or modify files | Disabled; requires configuration and approval |
| run_python_file | Execute Python scripts | Disabled |

## Security

The application follows a restricted-access approach:

- Filesystem path validation.
- Working directory restrictions.
- Strict function argument validation.
- Explicit permission checks.
- User approval for file-writing operations.
- API credentials stored in environment variables.
- Iteration and tool-call limits.
- Restricted logging of potentially sensitive data.

Files read by the agent may be transmitted to the configured LLM provider. Do not place credentials or confidential files in the accessible workspace.

### Experimental Docker Sandbox

The project includes an experimental Docker execution environment with:

- Network isolation.
- Read-only workspace mounting.
- CPU and memory limits.
- Process limits.
- Non-root execution.
- Linux capability restrictions.
- Execution timeout handling.

Build the experimental sandbox image:

```bash
docker build -f Dockerfile.sandbox \
  -t ai-agent-sandbox:1.0 .
```

Python execution through the AI agent remains disabled while sandbox integration, output limits, and cleanup guarantees are being evaluated.

The experimental sandbox should not be considered a production-grade security boundary.

## Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Agent loop behavior.
- Multiple tool calls.
- Conversation message handling.
- Function dispatching.
- Filesystem operations.
- Argument validation.
- Permission checks.
- API error handling.
- Execution limits.
- Token tracking.
- Experimental sandbox behavior.

API tests use mocking and do not require a live API key.

Docker integration tests require a running Docker engine and the sandbox image.

## Code Coverage

```bash
python -m pytest --cov=. --cov-branch \
  --cov-report=term-missing
```

Generate an HTML report:

```bash
python -m pytest --cov=. --cov-report=html
```

The report is generated at `htmlcov/index.html`.

## Code Quality

```bash
ruff check .
ruff format --check .
```

Automatically format the code:

```bash
ruff format .
```

## Continuous Integration

The GitHub Actions workflow is configured to run:

- Python 3.12, 3.13, and 3.14 compatibility checks.
- Dependency installation.
- Ruff linting.
- Formatting verification.
- Docker image building.
- Automated tests.
- Coverage report generation.

## Future Improvements

- Complete sandbox integration and bounded output handling.
- Verified container cleanup.
- Additional security testing.
- Support for more LLM providers.
- Git integration.
- Improved conversation context management.
- Configurable project workspaces.

## Acknowledgments

Inspired by the Build an AI Agent project from Boot.dev, extended with additional testing, validation, logging, CLI functionality, and experimental security features.