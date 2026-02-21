# DivisionGame

## Prerequisites
- [Python 3.12.8](https://www.python.org/downloads/release/python-3128/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Installation

### Install Python

Download and install **Python 3.12.8** from the [official Python website](https://www.python.org/downloads/release/python-3128/).

### Install uv

Follow the installation instructions provided by the [uv documentation](https://docs.astral.sh/uv/getting-started/installation/) to install the latest version of uv package.

### Setup virtual environment

Open a terminal window in the project's root and run command:
```shell
uv sync --no-dev
```
This will create a virtual environment at `.venv` and install all the required packages. Finally, activate your virtual environment:
 - MacOS/Linux: `source .venv/bin/activate`
 - Windows: `.venv\Scripts\activate`


## Usage

Use `.venv` for running application.

**Entry point**: `main.py`

**Example**:
```shell
source .venv/bin/activate
uv run main.py
```
## Contributing
If you are contributing to the project, please install the development dependencies by running `uv sync` without the `--no-dev` flag and install pre-commit hooks:
```shell
pre-commit install
```
Don't push any changes to the `master` branch. Instead, create a new branch and submit a pull request.

Project uses ruff linter. Cheks are run in pre-commit hook. Some errors can be fixed automatically by running `uv run ruff --fix`.
