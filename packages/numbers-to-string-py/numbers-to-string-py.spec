# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd numbers-to-string.py

Name:           numbers-to-string-py
Version:        0.0.11
Release:        1%{?dist}
Summary:        Convert lines of numbers in text into a string

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/numbers-to-string-py/
Source0:        https://didierstevens.com/files/software/numbers-to-string_v0_0_11.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
numbers-to-string.py converts sequences of numbers found in text into the
characters they represent, which helps decode scripts and payloads that store
strings as lists of character codes.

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
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.11-1
- Initial package (single-file public-domain Python script)
