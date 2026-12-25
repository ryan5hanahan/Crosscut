# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd pdfid.py

Name:           pdfid-py
Version:        0.2.10
Release:        1%{?dist}
Summary:        Scan a PDF for keywords that indicate suspicious or malicious content

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/pdf-tools/
Source0:        https://didierstevens.com/files/software/pdfid_v0_2_10.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
pdfid.py scans a PDF document for a set of keywords (such as /JS, /JavaScript,
/OpenAction, /AA, /Launch and /EmbeddedFile) whose presence often indicates
suspicious or malicious behaviour, giving a quick triage score without fully
parsing the file. It is a staple first-pass tool for malicious-document
analysis.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.2.10-1
- Initial package (single-file public-domain Python script)
