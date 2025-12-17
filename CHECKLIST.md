# Pre-Deployment Checklist

Use this checklist before deploying to PyPI.

## ✅ Code Quality

- [ ] All tests pass (`pytest`)
- [ ] No linting errors (`ruff check .`)
- [ ] Code is formatted (`black .`)
- [ ] Type checking passes (`mypy wyld_api`)
- [ ] All examples run without errors
- [ ] Package imports successfully

## ✅ Documentation

- [ ] README.md is complete and accurate
- [ ] All code examples in README work
- [ ] CHANGELOG.md is updated with new version
- [ ] Docstrings are clear and complete
- [ ] License file is present (LICENSE)

## ✅ Configuration

- [ ] Version number updated in `wyld_api/__init__.py`
- [ ] Version matches in pyproject.toml (if specified)
- [ ] Author information updated in pyproject.toml
- [ ] Repository URLs updated in pyproject.toml
- [ ] Keywords are relevant
- [ ] Classifiers are accurate

## ✅ Package Structure

- [ ] Package structure is correct:
  ```
  wyld_api/
    __init__.py
    client.py
    schemas.py
    py.typed
  ```
- [ ] All necessary files included in MANIFEST.in
- [ ] .gitignore excludes build artifacts
- [ ] No sensitive data (tokens, credentials) in code

## ✅ Testing

- [ ] Install locally works: `pip install -e .`
- [ ] Can import package: `from wyld_api import WyldAPIClient`
- [ ] All public APIs work as documented
- [ ] Examples in examples/ directory work
- [ ] Tests cover main functionality

## ✅ Build Process

- [ ] Build tools installed: `pip install build twine`
- [ ] Clean build: `rm -rf dist/ build/ *.egg-info`
- [ ] Build succeeds: `python -m build`
- [ ] Both wheel and sdist created in dist/

## ✅ Pre-Upload

- [ ] Tested on TestPyPI first
- [ ] PyPI account created
- [ ] API token generated (recommended)
- [ ] .pypirc configured (if using tokens)
- [ ] Package name is available on PyPI

## ✅ Post-Upload

- [ ] Package appears on PyPI
- [ ] Can install from PyPI: `pip install wyld-api`
- [ ] Imports work after PyPI install
- [ ] Git tag created: `git tag v0.1.0`
- [ ] Tag pushed to GitHub
- [ ] GitHub release created

## Quick Commands

```bash
# Run all checks
pytest && ruff check . && black --check .

# Build package
rm -rf dist/ build/ *.egg-info
python -m build

# Test upload (TestPyPI)
twine upload --repository testpypi dist/*

# Production upload (PyPI)
twine upload dist/*

# Tag release
git tag -a v0.1.0 -m "Release v0.1.0"
git push origin v0.1.0
```

## Version History

- [ ] v0.1.0 - Initial release (YYYY-MM-DD)
