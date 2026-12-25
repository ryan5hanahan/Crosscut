%global commit a395411ae1f5c262d0b80d06a45a445f696f3243
%global __brp_python_bytecompile %{nil}
%global __brp_mangle_shebangs %{nil}

Name:           dnschef
Version:        0.4
Release:        1%{?dist}
Summary:        Highly configurable DNS proxy for penetration testers

License:        BSD-3-Clause
URL:            https://github.com/iphelix/dnschef
# Snapshot of commit %{commit}; upstream publishes no release tarballs.
# Fetched from: %{url}/archive/%{commit}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
Requires:       python3-dnslib

%description
DNSChef is a highly configurable DNS proxy for penetration testers and malware
analysts. It can fake responses based on domain lists and selectively forward
others to real servers, which is useful for redirecting traffic during an
assessment or when examining malicious software.

%prep
%autosetup -n %{name}-%{commit}
# Strip the python shebang and exec bit from the module shipped as data.
sed -i '1{/^#!/d}' dnschef.py
chmod a-x dnschef.py

%build
# Nothing to build: run-from-source Python application.

%install
install -d %{buildroot}%{_datadir}/%{name}
install -pm 0644 dnschef.py dnschef.ini %{buildroot}%{_datadir}/%{name}/
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<EOF
#!/bin/sh
exec %{__python3} %{_datadir}/%{name}/dnschef.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
# No python3 in the build root; confirm we shipped the expected version.
grep -q 'DNSCHEF_VERSION = "%{version}"' dnschef.py

%files
%license LICENSE
%doc README CHANGELOG TODO dnschef.ini
%{_datadir}/%{name}/
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.4-1
- Initial crosscut package of dnschef 0.4 (git snapshot, datadir + wrapper)
