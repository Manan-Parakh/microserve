# Project tasks. Run `just` to list them. Why `just`: docs/adr/0003-task-runner-just.md

set default-list := true

# Install the locked environment with CUDA torch (see docs/adr/0004-torch-cpu-and-cuda-extras.md)
sync:
    uv sync --extra cu132

# Check lint and formatting (changes nothing)
lint:
    uv run ruff check .
    uv run ruff format --check .

# Apply safe lint fixes and formatting (rewrites files)
fmt:
    uv run ruff check --fix .
    uv run ruff format .

# Type-check with mypy (paths come from [tool.mypy] files)
type:
    uv run mypy

# Run the test suite
test:
    uv run pytest

# Run every check: lint, then types, then tests
check: lint type test
