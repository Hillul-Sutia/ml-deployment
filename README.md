# ML project with uv

This project uses Python 3.8, uv, and setuptools. `pyproject.toml` replaces the need for `requirements.txt` and `setup.py` in this workflow.

## Structure and names

```text
mine/
├── src/
│   ├── __init__.py
│   ├── exception.py
│   ├── logger.py
│   ├── utils.py
│   ├── components/
│   │   └── __init__.py
│   └── pipeline/
│       └── __init__.py
├── .python-version
├── .gitignore
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

The folder is named `mine`, the distribution is named `mlproject`, and the importable package is named `src`. These names are independent. Here, `src` is itself a package, rather than a container for another named package.

Keep `__init__.py` in each package directory. Once you implement functions, imports can use names such as `from src.utils import your_function`.

## Run this existing project

Run commands from the project root in PowerShell. Check that uv is installed with `uv --version`; otherwise follow the [installation instructions](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
# Create/update .venv using the committed lockfile.
uv sync --locked

# Check Python, package location, and installed distribution metadata.
uv run python --version
uv run python -c "import src; print(src.__file__)"
uv run python -c "from importlib.metadata import version; print(version('mlproject'))"

# Run the application.
uv run python main.py
```

`--locked` rejects a missing or outdated lockfile rather than changing it. After intentionally editing project configuration, use plain `uv sync` to update the lockfile and environment.

The current entry script runs data ingestion, data transformation, and model training, then prints the model's R² score.

### Windows path-length error and the shorter environment

Running `python main.py` from the original `.venv` failed while importing scikit-learn:

```text
ImportError: DLL load failed while importing _check_build: The filename or extension is too long.
```

The project sits inside a deeply nested directory. Inside its `.venv`, the full path to scikit-learn's `_check_build.cp38-win_amd64.pyd` was 251 characters long. This compiled Python extension failed to load. The subsequent message suggesting that scikit-learn was not built correctly was a generic diagnostic; it did not establish that rebuilding the package was necessary.

The Windows `LongPathsEnabled` registry setting was checked and was already `1`. Long-path support does not remove every application or DLL-loading limitation; applications must also support the relevant behavior. See [Microsoft's long-path documentation](https://learn.microsoft.com/en-us/windows/win32/fileio/maximum-file-path-limitation).

To shorten the paths used by installed packages, use a virtual environment at `C:\Users\ASUS\.venvs\mine` while keeping the source code in its existing directory. Run these commands from the project root in PowerShell:

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$env:USERPROFILE\.venvs\mine"
uv sync --locked
uv run python -c "import sklearn; print(sklearn.__version__)"
uv run python main.py
```

| Command | What it does |
| --- | --- |
| `$env:UV_PROJECT_ENVIRONMENT = "$env:USERPROFILE\.venvs\mine"` | Sets the environment location uv uses for project commands in this PowerShell session. `$env:USERPROFILE` expands to the current user's home directory, such as `C:\Users\ASUS`. This assignment only selects the path; it does not create, move, or activate an environment. |
| `uv sync --locked` | Creates the selected environment if needed and synchronizes the project's dependencies and editable project installation using `uv.lock`. It fails if the lockfile is missing or needs updating, rather than rewriting it. |
| `uv run python -c "import sklearn; print(sklearn.__version__)"` | Runs a short Python command in the selected environment. Successfully importing scikit-learn and printing its version verifies that this import works there. It does not verify the entire training pipeline. |
| `uv run python main.py` | Runs the project's entry script with Python and dependencies from the selected environment. |

Set `UV_PROJECT_ENVIRONMENT` again in each new PowerShell session before running uv project commands. Without it, uv normally returns to using the project's local `.venv`. These commands leave the original `.venv` in place and do not change which interpreter a bare `python` command or an IDE uses. Use `uv run` for the selected environment, and select its `Scripts\python.exe` separately in your IDE if needed. If the old `.venv` is activated, run `deactivate` before this sequence to avoid an environment mismatch warning.

This workaround was chosen to reduce package paths without moving the source tree or changing system settings. The commands above provide the import check and application run needed to validate the new environment; the original failure alone does not confirm that the full pipeline succeeds.

## Command order when starting from an empty folder

These steps document initial creation. Do not repeat initialization in the existing project.

### 1. Initialize with Python 3.8

From an empty project folder:

```powershell
uv init --name mlproject --python 3.8
```

This generates project metadata and records `3.8` in `.python-version`. Templates vary by uv version; use the structure and build configuration below for this project.

### 2. Create the packages and modules

Run these commands only when creating these files for the first time:

```powershell
New-Item -ItemType Directory -Force src/components, src/pipeline
New-Item -ItemType File src/__init__.py, src/exception.py, src/logger.py, src/utils.py, src/components/__init__.py, src/pipeline/__init__.py
```

### 3. Configure packaging in pyproject.toml

Keep the generated `[project]` section. Add these sections, replacing any existing build-system configuration rather than duplicating its table:

```toml
[build-system]
requires = ["setuptools>=61,<75"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["."]
include = ["src", "src.*"]
```

### 4. Create the environment and install your package

```powershell
uv sync
```

This creates `.venv` automatically if it is missing. uv can download the requested Python interpreter if needed; downloads require network access.

### 5. Add dependencies

To reproduce the dependency constraints used by this project:

```powershell
uv add "numpy>=1.24.4" "pandas>=2.0.3" "scikit-learn>=1.3.2" "seaborn>=0.13.2"
```

`uv add` updates `pyproject.toml`, resolves `uv.lock`, and synchronizes the environment. Another `uv sync` immediately afterward is normally unnecessary.

### 6. Verify and run

```powershell
uv run python --version
uv run python -c "from importlib.metadata import version; import src; print(version('mlproject')); print(src.__file__)"
uv run python main.py
```

An import from the project root alone can succeed because Python sees the local folder. Checking installed distribution metadata provides additional evidence that your project is installed.

### 7. Build when ready to distribute

```powershell
uv build
```

This produces a wheel and source archive in `dist/`. Building is optional during everyday development. See the [uv package build guide](https://docs.astral.sh/uv/guides/package/).

## Understand the project metadata

The current project configuration includes:

```toml
[project]
name = "mlproject"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.8"
dependencies = [
    "numpy>=1.24.4",
    "pandas>=2.0.3",
    "scikit-learn>=1.3.2",
    "seaborn>=0.13.2",
]
```

| Field | Meaning |
| --- | --- |
| `[project]` | Starts the standard project metadata table. |
| `name` | Distribution name used for installation and package metadata. |
| `version` | Your project's release version, independent of the Python version. |
| `description` | Short project summary; replace the placeholder as the project develops. |
| `readme` | File used as the detailed package description. |
| `requires-python` | Declares support for Python 3.8 and newer; it does not select exactly Python 3.8. |
| `dependencies` | Third-party packages required by the project and their allowed versions. |

For example, `numpy>=1.24.4` allows NumPy 1.24.4 or newer, subject to Python compatibility and other dependency constraints. It does not require the newest NumPy release.

`.python-version` selects Python 3.8 locally. `uv.lock` records resolved versions, including Python and platform conditions where needed. Commit both for this application.

## Understand the build configuration

`[build-system]` selects `setuptools.build_meta` as the build backend. Its `requires` field supplies setuptools in an isolated build environment, separate from application dependencies. The range `>=61,<75` keeps the backend compatible with Python 3.8.

`[tool.setuptools.packages.find]` controls package discovery:

- `where = ["."]` searches the project root.
- `include = ["src", "src.*"]` includes `src` and subpackages such as `src.components` and `src.pipeline`.
- Modules inside these packages, such as `src/utils.py`, are included with them.

The root-level `main.py` is a development entry script. This configuration does not install it as a command-line application.

## What uv sync does

With a build system configured, `uv sync` resolves or checks the lockfile, creates the environment if needed, synchronizes dependencies, and builds and installs your project in editable mode. By default, it also removes extraneous environment packages.

Editable installation means source-code changes are available without reinstalling. Setuptools may generate `mlproject.egg-info`, which contains package metadata.

You do not need to sync after every Python code edit. Sync after manually changing dependencies or packaging configuration. `uv run` also checks and synchronizes the environment before executing your command. See [uv's syncing documentation](https://docs.astral.sh/uv/concepts/projects/sync/).

## Everyday commands and environment activation

```powershell
# Run without manually activating .venv.
uv run python main.py

# Add or remove a dependency (examples).
uv add matplotlib
uv remove matplotlib

# Intentionally upgrade within the declared constraints.
uv sync --upgrade-package numpy

# Inspect dependencies.
uv tree
```

`uv venv` explicitly creates an environment but does not install project dependencies. Usually `uv sync` is sufficient.

Activation is optional with `uv run`. To activate manually in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
deactivate
```

## Rename the distribution

Change `name` in `[project]`, then run `uv sync`. Update documentation and metadata-check commands to use the new name. This does not rename the folder, `src` package, or GitHub repository.

## Git tracking

Track source code, `pyproject.toml`, `.python-version`, and `uv.lock`. The existing `.gitignore` excludes `.venv`, bytecode, `*.egg-info`, `build/`, and `dist/`.

```powershell
git add .gitignore .python-version main.py pyproject.toml src uv.lock README.md
git status
git commit -m "Initialize uv project and package structure"
```

If `origin` is configured and you intend to upload the commit:

```powershell
git push origin main
```

`git ls-files` shows tracked files, including newly staged files. `git add` starts tracking previously untracked files.
