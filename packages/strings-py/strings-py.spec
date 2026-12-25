# Python script (Didier Stevens). strings.py imports its companion module
# reextra.py at startup, so both are installed into a private libexec dir and a
# small wrapper on $PATH runs the tool with that directory on sys.path. The
# command is named strings-py to avoid clashing with binutils' /usr/bin/strings.
%global __brp_python_bytecompile %{nil}
%global cmd strings-py

Name:           strings-py
Version:        0.0.11
Release:        1%{?dist}
Summary:        Extract strings from files with regex filtering and ranking

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2020/12/19/update-strings-py-version-0-0-6/
Source0:        https://didierstevens.com/files/software/strings_V0_0_11.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3
# Optional features: PE section parsing and encrypted-ZIP input.
Recommends:     python3-pefile
Recommends:     python3-pyzipper

%description
strings.py extracts printable strings from files, extending the classic
strings utility with regular-expression include/exclude filters, length
control, sorting and ranking, and the ability to read strings from inside PE
files and ZIP archives. It is useful for triaging binaries and malware samples.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python scripts.

%install
install -d %{buildroot}%{_libexecdir}/%{name}
sed "1s|^#!.*|#!%{__python3}|" strings.py > %{buildroot}%{_libexecdir}/%{name}/strings.py
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/strings.py
install -pm 0644 reextra.py %{buildroot}%{_libexecdir}/%{name}/reextra.py
# Wrapper on $PATH, named strings-py so it does not shadow binutils strings(1).
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{cmd} <<EOF
#!/bin/sh
exec %{__python3} %{_libexecdir}/%{name}/strings.py "\$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%check
%{buildroot}%{_bindir}/%{cmd} --help 2>&1 | grep -qi 'usage\|strings'

%files
%{_bindir}/%{cmd}
%{_libexecdir}/%{name}/

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.11-1
- Initial package (public-domain Python script with companion reextra module)
