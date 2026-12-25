# Single-file Python script (Didier Stevens). Installed directly to the bindir
# with a sanitized python3 shebang; nothing to compile.
%global __brp_python_bytecompile %{nil}
%global cmd myjson-filter.py

Name:           myjson-filter-py
Version:        0.0.9
Release:        1%{?dist}
Summary:        Filter and transform MyJSON item streams produced by Didier Stevens tools

License:        LicenseRef-Fedora-Public-Domain
URL:            https://blog.didierstevens.com/2022/04/09/new-tool-myjson-filter-py/
Source0:        https://didierstevens.com/files/software/myjson-filter_V0_0_9.zip#/%{name}-%{version}.zip

BuildArch:      noarch
BuildRequires:  unzip
Requires:       python3

%description
myjson-filter.py filters and transforms the "MyJSON" item streams that several
Didier Stevens analysis tools emit, letting you select, hash, decode and
re-emit extracted items in an analysis pipeline.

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.9-1
- Initial package (single-file public-domain Python script)
