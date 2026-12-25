# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd xmldump.py

Name:           xmldump-py
Version:        0.0.10
Release:        1%{?dist}
Summary:        Parse XML files and dump selected elements, text and attributes

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2017/12/18/new-tool-xmldump-py/
Source0:        https://didierstevens.com/files/software/xmldump_V0_0_10.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
xmldump.py parses an XML document and dumps selected pieces of it (element
text, attributes, pretty-printed trees), which is useful for inspecting the
XML parts of OOXML/Office documents and other XML-based artifacts.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.10-1
- Initial package (single-file public-domain Python script)
