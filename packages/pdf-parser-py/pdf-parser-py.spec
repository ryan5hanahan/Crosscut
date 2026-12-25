# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd pdf-parser.py

Name:           pdf-parser-py
Version:        0.7.14
Release:        1%{?dist}
Summary:        Parse a PDF document and walk its objects, streams and references

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/pdf-tools/
Source0:        https://didierstevens.com/files/software/pdf-parser_V0_7_14.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
pdf-parser.py parses a PDF document and identifies its fundamental elements
(objects, streams, cross-reference tables and trailers) without rendering it.
It can search for names, follow references, decompress and dump stream content
and raw objects, making it a core tool for dissecting malicious PDFs.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.7.14-1
- Initial package (single-file public-domain Python script)
