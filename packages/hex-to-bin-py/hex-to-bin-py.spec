# Single-file, stdlib-only Python script (Didier Stevens). We install it
# directly to the bindir with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd hex-to-bin.py

Name:           hex-to-bin-py
Version:        0.0.5
Release:        1%{?dist}
Summary:        Convert hexadecimal text into its raw binary form

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/programs/hex-to-bin-py/
Source0:        https://didierstevens.com/files/software/hex-to-bin_V0_0_5.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
hex-to-bin.py reads hexadecimal text (optionally embedded in other text) and
writes out the corresponding raw bytes, handling several common hex dump
layouts. Handy for reconstructing binary data from reports and logs.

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
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.5-1
- Initial package (single-file public-domain Python script)
