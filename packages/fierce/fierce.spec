Name:           fierce
Version:        1.6.0
Release:        1%{?dist}
Summary:        DNS reconnaissance tool for locating non-contiguous IP space

License:        GPL-3.0-or-later
URL:            https://github.com/mschwager/fierce
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%description
fierce is a semi-lightweight DNS reconnaissance tool that helps locate
non-contiguous IP space and hostnames for a given domain. It performs zone
transfers, name-server discovery, forward and reverse lookups and subdomain
brute-forcing to map an organisation's external DNS footprint.

%prep
%autosetup -n %{name}-%{version}
# Upstream pins dnspython to an old exact version; relax it so the package can
# depend on the dnspython shipped by Fedora.
sed -i 's/^dnspython = .*/dnspython = "*"/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files fierce

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/fierce

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.6.0-1
- Initial crosscut package of fierce 1.6.0
