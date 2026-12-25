# wfuzz — DEFERRED

## Status
Not packaged for Fedora 45. No spec is shipped so the repo build skips this dir.

## Pinned upstream examined
- Repo: https://github.com/xmendez/wfuzz
- Last release: v3.1.0 (2021-05). This is the final release; the project is
  unmaintained (last commit years ago).

## Blocker
wfuzz 3.1.0 is incompatible with the Python interpreter on Fedora 45
(Python 3.14+) and cannot be built or run without carrying a patch set that
amounts to forking the project:

1. Build fails outright. `setup.py` declares an invalid PEP 440 requirement:
   `install_requires = [... 'pyparsing>=2.4*;python_version>="3.5"', ...]`.
   `2.4*` is not a legal version in a `>=` specifier, and current setuptools
   rejects it:
   `error in wfuzz setup command: 'install_requires' must be ... valid
   project/version requirement specifiers`.
2. Even with that patched, the code uses stdlib APIs removed in modern Python:
   - `src/wfuzz/externals/moduleman/plugin.py`: `from collections import Callable`
     (removed in Python 3.10).
   - `src/wfuzz/externals/moduleman/loader.py`: `imp.find_module` /
     `imp.load_module` (the `imp` module was removed in Python 3.12).
   - `src/wfuzz/helpers/file_func.py`: `import pkg_resources`
     (removed from default setuptools; not present on F45).
   These are in the plugin loader that runs on every invocation, so the tool
   fails at import time. Fixing them spans several modules and would require
   maintaining a downstream fork.

## Recommended alternative
- Prefer an actively maintained web fuzzer for the same role:
  **ffuf** (Go) or **feroxbuster** (Rust). Both are standard in security
  distros, build cleanly, and cover wfuzz's directory/parameter/payload
  fuzzing use cases. One of these should be the catalog's default fuzzer.
- If wfuzz specifically is required, ship it in an isolated venv/pipx with a
  patched `setup.py`, pinned old `pyparsing`, and the `imp`/`collections`/
  `pkg_resources` call sites patched for the target Python — not as a native
  Fedora RPM.
