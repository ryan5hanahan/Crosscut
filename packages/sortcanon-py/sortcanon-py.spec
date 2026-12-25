# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd sortcanon.py

Name:           sortcanon-py
Version:        0.0.3
Release:        1%{?dist}
Summary:        Sort text lines by a canonical form (IP, domain, length, value)

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2022/06/18/new-tool-sortcanon-py/
Source0:        https://didierstevens.com/files/software/sortcanon_V0_0_3.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
sortcanon.py sorts the lines of a text file according to a canonical form of
each line rather than its literal bytes, supporting sort keys such as IPv4
address, domain name, numeric value and length. It is handy for normalising
and de-duplicating indicator lists.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python script.

%install
install -d %{buildroot}%{_bindir}
sed "1s|^#!.*|#!%{__python3}|" %{cmd} > %{buildroot}%{_bindir}/%{cmd}
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%files
%{_bindir}/%{cmd}

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.3-1
- Initial package (single-file public-domain Python script)
