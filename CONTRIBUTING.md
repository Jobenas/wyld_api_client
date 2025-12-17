# Contributing to Wyld API Client

Thank you for your interest in contributing to the Wyld API Client!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/wyld-api.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Install development dependencies: `pip install -e ".[dev]"`

## Development Setup

```bash
# Install the package in editable mode with dev dependencies
pip install -e ".[dev]"

# Or using uv
uv sync --all-extras
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=wyld_api --cov-report=html

# Run specific test
pytest tests/test_wyld_api.py::TestWyldAPIClient::test_client_initialization
```

## Code Style

We use:
- `black` for code formatting
- `ruff` for linting
- `mypy` for type checking

```bash
# Format code
black wyld_api tests examples

# Lint code
ruff check wyld_api tests examples

# Type check
mypy wyld_api
```

## Submitting Changes

1. Make your changes
2. Add tests for new functionality
3. Ensure all tests pass
4. Format and lint your code
5. Commit with a clear message
6. Push to your fork
7. Open a Pull Request

## Pull Request Guidelines

- Include tests for new features
- Update documentation as needed
- Follow existing code style
- Keep changes focused and atomic
- Write clear commit messages

Thank you for contributing!
