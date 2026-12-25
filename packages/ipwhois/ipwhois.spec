Name:           ipwhois
Version:        1.3.0
Release:        1%{?dist}
Summary:        Retrieve and parse whois and RDAP data for IP addresses

License:        BSD-2-Clause
URL:            https://github.com/secynic/ipwhois
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel

%description
ipwhois is a Python library and command-line toolset for retrieving and parsing
whois and RDAP registration data for IPv4 and IPv6 addresses, including network
ownership, allocation and abuse-contact information. It is used for network
investigation and enrichment of indicators during an assessment.

%prep
%autosetup -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files ipwhois

%check
# The ipwhois.scripts.* CLI modules run argparse at import time, so exclude them
# from the import self-test (importing them would demand CLI arguments).
%pyproject_check_import -e 'ipwhois.scripts.*'

%files -f %{pyproject_files}
%license LICENSE.txt
%doc README.rst
%{_bindir}/ipwhois_cli
%{_bindir}/ipwhois_utils_cli

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 1.3.0-1
- Initial crosscut package of ipwhois 1.3.0
