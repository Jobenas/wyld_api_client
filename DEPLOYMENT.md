# Deployment Guide

This guide will help you deploy the Wyld API package to PyPI.

## Prerequisites

1. Create accounts on:
   - [PyPI](https://pypi.org/account/register/)
   - [TestPyPI](https://test.pypi.org/account/register/) (for testing)

2. Install build tools:
   ```bash
   pip install build twine
   # Or with uv
   uv pip install build twine
   ```

## Prepare for Release

1. **Update version** in `wyld_api/__init__.py`:
   ```python
   __version__ = "0.1.0"  # Update this
   ```

2. **Update CHANGELOG.md** with release notes

3. **Update README.md** with:
   - Your name/email in author fields
   - Your GitHub username in URLs
   - Any additional documentation

4. **Update pyproject.toml**:
   - Replace placeholder author info
   - Update repository URLs
   - Verify dependencies

## Build the Package

```bash
# Clean previous builds
rm -rf dist/ build/ *.egg-info

# Build the package
python -m build

# This creates:
# - dist/wyld_api-0.1.0-py3-none-any.whl
# - dist/wyld_api-0.1.0.tar.gz
```

## Test the Build Locally

```bash
# Install locally to test
pip install -e .

# Run tests
pytest

# Try importing
python -c "from wyld_api import WyldAPIClient; print('Success!')"
```

## Upload to TestPyPI (Recommended First)

```bash
# Upload to TestPyPI
python -m twine upload --repository testpypi dist/*

# Install from TestPyPI to verify
pip install --index-url https://test.pypi.org/simple/ wyld-api

# Test the installation
python -c "from wyld_api import WyldAPIClient; print('Test successful!')"
```

## Upload to PyPI (Production)

```bash
# Upload to PyPI
python -m twine upload dist/*

# Enter your PyPI credentials when prompted
# Username: __token__
# Password: <your-pypi-token>
```

## Use API Tokens (Recommended)

1. Go to PyPI → Account Settings → API tokens
2. Create a new token
3. Store in `~/.pypirc`:

```ini
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-AgEIcHlwaS5vcmc...

[testpypi]
username = __token__
password = pypi-AgENdGVzdC5weXBpLm9yZw...
```

## Verify the Upload

1. Check your package page: `https://pypi.org/project/wyld-api/`
2. Install from PyPI:
   ```bash
   pip install wyld-api
   ```
3. Test the installation:
   ```python
   from wyld_api import WyldAPIClient
   print("Successfully installed from PyPI!")
   ```

## Post-Release

1. Create a git tag:
   ```bash
   git tag -a v0.1.0 -m "Release version 0.1.0"
   git push origin v0.1.0
   ```

2. Create a GitHub release with the changelog

## Version Bumping

For future releases:

1. Update version in `wyld_api/__init__.py`
2. Update `CHANGELOG.md`
3. Rebuild and upload:
   ```bash
   rm -rf dist/
   python -m build
   python -m twine upload dist/*
   ```

## Troubleshooting

### Build Errors
- Ensure all required files are present
- Check `MANIFEST.in` includes necessary files
- Verify `pyproject.toml` is valid

### Upload Errors
- Check credentials
- Ensure version number is unique (PyPI doesn't allow re-uploading same version)
- Verify package name isn't taken

### Import Errors
- Check package structure (`wyld_api/` directory)
- Verify `__init__.py` exports are correct
- Test locally with `pip install -e .` first

## Continuous Deployment (Optional)

Consider setting up GitHub Actions for automated releases:

```yaml
# .github/workflows/publish.yml
name: Publish to PyPI

on:
  release:
    types: [created]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    - name: Build and publish
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: |
        python -m build
        twine upload dist/*
```

## Resources

- [PyPI Help](https://pypi.org/help/)
- [Python Packaging Guide](https://packaging.python.org/)
- [Twine Documentation](https://twine.readthedocs.io/)
