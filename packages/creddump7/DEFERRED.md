# creddump7 — DEFERRED

Blocker: the only tagged upstream release (v0.1, CiscoCXSecurity/creddump7) is
Python 2 source (print statements, py2-only syntax across framework/ and the
cachedump/lsadump/pwdump entry points). Fedora 45 ships no python2 interpreter,
and no py3 release has been tagged — only an unversioned master branch.

Alternative: package from a pinned master commit once upstream cuts a py3-tagged
release, or carry a 2to3 port as a patch (out of scope for a first-attempt,
no-iterate build).
