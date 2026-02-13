set shell := ["bash", "-euo", "pipefail", "-c"]

# List available commands
default:
    @just --list

# Build package artifacts and validate metadata/rendering
build:
    rm -rf dist
    uv build
    uvx twine check dist/*

# Upload to TestPyPI (requires TWINE_PASSWORD_TEST)
publish-test: build
    : "${TWINE_PASSWORD_TEST:?Set TWINE_PASSWORD_TEST to a TestPyPI token.}"
    TWINE_USERNAME=__token__ TWINE_PASSWORD="$TWINE_PASSWORD_TEST" \
      uvx twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# Upload to PyPI (requires TWINE_PASSWORD)
publish: build
    : "${TWINE_PASSWORD:?Set TWINE_PASSWORD to a PyPI token.}"
    TWINE_USERNAME=__token__ TWINE_PASSWORD="$TWINE_PASSWORD" \
      uvx twine upload --repository-url https://upload.pypi.org/legacy/ dist/*

# Run the demo to see example output from all three renderers
demo:
    uv run python examples/demo.py

# Run all tests
test *args:
    uv run pytest tests/ {{ args }}

# Run tests with verbose output
test-v *args:
    uv run pytest tests/ -v {{ args }}

# Run only the fast tests (skip cross-validation against Rust)
test-fast:
    uv run pytest tests/ -v --ignore=tests/test_cross_validation.py

# Run only the cross-validation tests against the Rust reference
test-xval:
    uv run pytest tests/test_cross_validation.py -v

# Run a specific renderer's tests (ascii, ascii_large, box_drawing, pad)
test-renderer renderer:
    uv run pytest tests/test_{{ renderer }}.py -v

# Install/sync dependencies
sync:
    uv sync

# Build the Rust reference binary (needed for cross-validation tests)
build-rust-ref:
    cd tests/rust_reference && cargo build --release

# Type check with pyright
check:
    uv run pyright src/

# Format with ruff
fmt:
    uv run ruff format src/ tests/

# Lint with ruff
lint:
    uv run ruff check src/ tests/

# Clean build artifacts
clean:
    rm -rf .pytest_cache .ruff_cache build dist wheels __pycache__ src/renderdag/__pycache__ tests/__pycache__
    find . -name '*.pyc' -delete
