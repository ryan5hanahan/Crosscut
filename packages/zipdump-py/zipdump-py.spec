# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd zipdump.py

Name:           zipdump-py
Version:        0.0.36
Release:        1%{?dist}
Summary:        Analyse ZIP files and their contents for triage and malware analysis

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/zipdump/
Source0:        https://didierstevens.com/files/software/zipdump_v0_0_36.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
zipdump.py analyses ZIP files: it lists the records of a ZIP archive and lets
you dump, search and hash the contained files, including nested archives and
OOXML/Office documents, for forensic triage and malware analysis.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.36-1
- Initial package (single-file public-domain Python script)
