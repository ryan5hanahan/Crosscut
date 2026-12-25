# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd sets.py

Name:           sets-py
Version:        0.0.1
Release:        1%{?dist}
Summary:        Set operations (union, intersection, subtraction, xor) on two files

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/sets-py/
Source0:        https://didierstevens.com/files/software/sets_V0_0_1.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
sets.py performs set operations - union, intersection, subtraction and
exclusive or - on the lines of two files, a convenient helper for comparing
wordlists, indicator lists and similar data.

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
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.1-1
- Initial package (single-file public-domain Python script)
