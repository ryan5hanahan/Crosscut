# evil-winrm — deferred (TD)

Ruby gem with a runtime gem-dependency tree not packaged in Fedora 45; building a
proper RPM requires packaging the whole transitive gem chain (large, and several
deps are themselves unpackaged). Mock build failed on unresolved gem deps.

**Recommended delivery:** install via `gem install evil-winrm` inside a container or a
per-user rbenv/bundler environment, or add a `crosscut-extras`-style fetch
recipe. Revisit if Fedora gains the dep gems or if we stand up a gem-vendoring
build.
