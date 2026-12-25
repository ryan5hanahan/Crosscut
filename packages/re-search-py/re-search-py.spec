# Python script (Didier Stevens). re-search.py imports its companion module
# reextra.py at startup, so both are installed into a private libexec dir and a
# small wrapper on $PATH runs the tool with that directory on sys.path.
%global __brp_python_bytecompile %{nil}
%global cmd re-search.py

Name:           re-search-py
Version:        0.0.23
Release:        1%{?dist}
Summary:        Extract strings matching regular expressions (built-in library of regexes)

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2023/04/03/update-re-search-py-version-0-0-22/
Source0:        https://didierstevens.com/files/software/re-search_V0_0_23.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
re-search.py searches text and binary input for substrings matching regular
expressions, shipping a built-in library of named expressions (e-mail
addresses, URLs, IPv4 addresses, BTC addresses and more) as well as accepting
custom patterns. It is widely used to extract indicators of compromise from
files and malware output.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python scripts.

%install
install -d %{buildroot}%{_libexecdir}/%{name}
sed "1s|^#!.*|#!%{__python3}|" %{cmd} > %{buildroot}%{_libexecdir}/%{name}/%{cmd}
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/%{cmd}
install -pm 0644 reextra.py %{buildroot}%{_libexecdir}/%{name}/reextra.py
# Wrapper on $PATH: run the real script by absolute path so its own directory
# (holding reextra.py) is first on sys.path.
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{cmd} <<EOF
#!/bin/sh
exec %{__python3} %{_libexecdir}/%{name}/%{cmd} "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%check
%{buildroot}%{_bindir}/%{cmd} --help 2>&1 | grep -qi 'usage\|re-search'

%files
%{_bindir}/%{cmd}
%{_libexecdir}/%{name}/

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.23-1
- Initial package (public-domain Python script with companion reextra module)
