# capa (flare-capa) — DEFERRED

Version targeted: 10.0.0 (tag v10.0.0, verified on GitHub).

## Blocker
capa's hard dependencies include the FLARE/vivisect analysis stack and .NET
parsers that are not packaged in Fedora 45:
`vivisect`, `viv-utils[flirt]`, `dncil`, `dnfile`, `ida-netnode`,
`ida-settings` (the last two are IDA Pro plugin helpers). `vivisect` in
particular is a large disassembly framework with its own transitive deps and no
Fedora package. `%pyproject_buildrequires` cannot resolve these against the
Fedora repos, so the tree does not close.

## Alternative
Ship capa as the upstream standalone PyInstaller release binary
(github.com/mandiant/capa/releases — a single self-contained executable that
bundles vivisect et al.), dropped into the crosscut extras layer, or via a
pipx/venv install. A native RPM would require packaging vivisect, viv-utils,
dncil and dnfile for Fedora first.
