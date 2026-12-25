# mitmproxy — DEFERRED

Version targeted: 12.3.2 (tag v12.3.2, verified on GitHub).

## Blocker
mitmproxy 12.x has a hard runtime dependency on `mitmproxy_rs>=0.12.16`, a
Rust extension module built with maturin/cargo from a separate crate. It is
not packaged in Fedora 45 and would itself need a full Rust/maturin RPM
(multiple vendored crates) before mitmproxy could be packaged cleanly.

On top of that, ~25 of its Python dependencies carry exact upper-version pins
(`<=`), e.g. `aioquic<=1.9.3`, `backports.zstd==1.7.0`, `kaitaistruct<=0.11`,
`publicsuffix2<=2.20191221`, `pyparsing<=3.3.3`. Several of these are absent
from Fedora or ship at versions outside the pinned ranges, so
`%pyproject_buildrequires` cannot resolve against the Fedora repos.

## Alternative
Ship mitmproxy via `pipx`/isolated venv (it vendors its own wheels including
mitmproxy_rs from PyPI), or as a container image in the crosscut extras layer,
rather than a native RPM. Revisit if/when Fedora packages `python3-mitmproxy_rs`.
