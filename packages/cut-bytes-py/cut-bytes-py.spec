# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd cut-bytes.py

Name:           cut-bytes-py
Version:        0.0.11
Release:        1%{?dist}
Summary:        Select and extract a sequence of bytes from a file or stdin

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/cut-bytes/
Source0:        https://didierstevens.com/files/software/cut-bytes_V0_0_11.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
cut-bytes.py extracts a selected sequence of bytes from a file (or standard
input), supporting flexible position/length expressions. It is useful for
carving fields and payloads out of binary artifacts during malware triage.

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
