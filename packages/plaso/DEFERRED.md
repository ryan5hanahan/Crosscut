# plaso — DEFERRED

Version targeted: 20261027 (tag 20261027, verified on GitHub).

## Blocker
plaso's runtime dependency set is the log2timeline ecosystem and the libyal
C-extension family: dfvfs, dfwinreg, dfdatetime, dtfabric, acstore, artifacts,
pytsk3, plus ~40 `lib*-python` bindings (libbde, libesedb, libevtx, libewf,
libfsntfs, libscca, libregf, libvshadow, …). None of these are packaged in
Fedora 45, and each libyal binding is itself a separately-built C library with
SWIG/pygen bindings. `%pyproject_buildrequires` cannot resolve any of them from
the Fedora repos, so the dependency tree does not close.

## Alternative
Packaging plaso natively means first packaging the entire libyal + dfVFS stack
(~45 RPMs) — a project in its own right. Ship plaso via the upstream
log2timeline Docker image (`log2timeline/plaso`) in the crosscut extras/
container layer, or via a dedicated pipx/venv install, until the libyal stack
is packaged for Fedora.
