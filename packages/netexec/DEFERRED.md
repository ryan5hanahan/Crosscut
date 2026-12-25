# netexec (nxc) — DEFERRED

Version targeted: 1.5.1 (tag v1.5.1, verified on GitHub).

## Blocker
Two independent blockers:

1. **Git-URL dependencies.** `pyproject.toml` pins four deps to VCS URLs:
   `certipy-ad @ git+https://github.com/Pennyw0rth/Certipy`,
   `impacket @ git+https://github.com/fortra/impacket`,
   `oscrypto @ git+https://github.com/wbond/oscrypto`,
   `pynfsclient @ git+https://github.com/Pennyw0rth/NfsClient`.
   `%pyproject_buildrequires` cannot turn a `git+` requirement into a Fedora
   BuildRequires, and Fedora forbids fetching VCS sources at build time.

2. **Non-Fedora Python libraries.** ~15 further hard deps are niche AD/attack
   libraries absent from Fedora 45: aardwolf, asyauth, dploot, dsinternals,
   lsassy, masky, minikerberos, pypsrp, pypykatz, pylnk3, bloodhound-ce, etc.

The build backend is also `poetry-dynamic-versioning`, which derives the
version from git tags and fails against a release tarball with no `.git`.

## Alternative
NetExec is maintained as a `pipx install netexec` tool upstream (it vendors the
git deps as resolved wheels on PyPI). Ship it via pipx or a container in the
crosscut extras layer. A native RPM would require packaging impacket-from-fork,
certipy-ad, and the ~15 AD libraries first.
