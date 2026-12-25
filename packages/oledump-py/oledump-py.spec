# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile. The tool requires the
# olefile module at runtime to read OLE structured-storage (Office) files.
%global __brp_python_bytecompile %{nil}
%global cmd oledump.py

Name:           oledump-py
Version:        0.0.85
Release:        1%{?dist}
Summary:        Analyse OLE (Compound File Binary) documents such as Office files

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/oledump-py/
Source0:        https://didierstevens.com/files/software/oledump_V0_0_85.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
# oledump imports olefile at startup; needed to run the tool (and its %%check).
BuildRequires:  python3-olefile
Requires:       python3
Requires:       python3-olefile
# Optional analysis features: bitstruct (BIFF plugin) and YARA scanning.
Recommends:     python3-bitstruct
Recommends:     python3-yara

%description
oledump.py analyses OLE Compound File Binary documents (the legacy Microsoft
Office format and other OLE files). It lists the streams of a document and lets
you select, decode and dump individual streams, extract VBA macros and run
plugins/decoders, making it a central tool for malicious-document analysis.

%prep
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: run-from-source Python script.

%install
install -d %{buildroot}%{_bindir}
sed "1s|^#!.*|#!%{__python3}|" %{cmd} > %{buildroot}%{_bindir}/%{cmd}
chmod 0755 %{buildroot}%{_bindir}/%{cmd}

%check
%{buildroot}%{_bindir}/%{cmd} --help 2>&1 | grep -qi oledump

%files
%{_bindir}/%{cmd}

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.85-1
- Initial package (single-file public-domain Python script)
