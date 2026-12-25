# Nishang is a collection of PowerShell scripts and payloads. There is nothing
# to build or execute on the packaging host; the scripts are shipped as data
# under %{_datadir}, matching the layout other distributions use.
%global __brp_mangle_shebangs %{nil}

Name:           nishang
Version:        0.7.6
Release:        1%{?dist}
Summary:        Collection of PowerShell scripts and payloads for offensive security

License:        BSD-3-Clause
URL:            https://github.com/samratashok/nishang
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

%description
Nishang is a framework and collection of scripts and payloads which enables
usage of PowerShell for offensive security, penetration testing and red
teaming. It includes scripts for enumeration, privilege escalation, lateral
movement, exfiltration and post-exploitation, usable during all phases of an
engagement.

%prep
%autosetup -n %{name}-%{version}
rm -rf .git .gitignore .gitattributes

%build
# Nothing to build: data-only collection of PowerShell scripts.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a . %{buildroot}%{_datadir}/%{name}/
# Drop VCS leftovers and the copies shipped separately via %%license/%%doc.
(cd %{buildroot}%{_datadir}/%{name} && rm -f LICENSE README.md)
find %{buildroot}%{_datadir}/%{name} -type d -exec chmod 0755 {} +
find %{buildroot}%{_datadir}/%{name} -type f -exec chmod 0644 {} +

%files
%license LICENSE
%doc README.md CHANGELOG.txt DISCLAIMER.txt
%{_datadir}/%{name}/

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.7.6-1
- Initial package (data-only PowerShell script collection)
