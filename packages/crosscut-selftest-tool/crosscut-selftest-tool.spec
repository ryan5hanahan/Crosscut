Name:           crosscut-selftest-tool
Version:        0
Release:        1%{?dist}
Summary:        Dependency-chain fixture tool for the local repo self-test
License:        MIT
BuildArch:      noarch
# The whole point of the fixture: this dep must resolve through out/repo, and a
# clean transaction must FAIL if crosscut-selftest-lib is absent [T0.4].
Requires:       crosscut-selftest-lib

%description
Throwaway fixture for T0.4. Installs /usr/bin/crosscut-selftest, which sources
the fixture library and prints an ok line. Not shipped in any profile.

%build
# nothing to build

%install
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/crosscut-selftest <<'EOF'
#!/bin/sh
. %{_datadir}/crosscut-selftest-lib/lib.sh
crosscut_selftest_lib_ok && echo tool-ok
EOF
chmod 0755 %{buildroot}%{_bindir}/crosscut-selftest

%files
%{_bindir}/crosscut-selftest

%changelog
* Mon Dec 22 2026 crosscut <noreply@crosscut.invalid> - 0-1
- Initial self-test fixture
