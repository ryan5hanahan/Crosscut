Name:           unicorn-magic
Version:        3.9
Release:        1%{?dist}
Summary:        Generate PowerShell and shellcode downgrade/injection payloads

License:        BSD-3-Clause
URL:            https://github.com/trustedsec/unicorn
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        unicorn-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
Requires:       python3

%description
Magic Unicorn generates PowerShell downgrade-attack and shellcode injection
payloads (via Metasploit, cobalt-strike-style shellcode, HTA, macro, CRT and
other delivery methods) for use in authorised red-team engagements.

%prep
%autosetup -n unicorn-%{version}

%install
# unicorn.py reads its templates/ relative to the working directory, so install
# the tree under a private data dir and ship a wrapper that runs it from there.
appdir=%{buildroot}%{_datadir}/%{name}
install -d "$appdir"
cp -a unicorn.py templates "$appdir/"
sed -i '1s|.*|#!%{__python3}|' "$appdir/unicorn.py"
chmod 0755 "$appdir/unicorn.py"

install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
cd %{_datadir}/%{name} || exit 1
exec %{__python3} ./unicorn.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
%{__python3} -m py_compile unicorn.py

%files
%license LICENSE.txt
%doc README.md CHANGELOG.txt CREDITS.txt
%{_bindir}/%{name}
%{_datadir}/%{name}

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 3.9-1
- Initial crosscut package of TrustedSec Magic Unicorn v3.9
