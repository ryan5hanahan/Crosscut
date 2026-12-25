Name:           volatility3
Version:        2.28.2
Release:        1%{?dist}
Summary:        Memory forensics framework for analyzing RAM images

# Volatility Software License, an Apache-2.0-based license.
License:        VSL-1.0
URL:            https://github.com/volatilityfoundation/volatility3
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  pyproject-rpm-macros

# Optional analysis backends that are packaged in Fedora; pull them in so the
# common plugins (yara scanning, disassembly, crypto) work out of the box.
Recommends:     python3-yara
Recommends:     python3-capstone
Recommends:     python3-pycryptodomex

%description
Volatility 3 is the open-source memory forensics framework for incident
response and malware analysis. It extracts digital artifacts from volatile
memory (RAM) samples, providing the vol and volshell command-line tools.

%prep
%autosetup -p1 -n %{name}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files volatility3

%check
# Plugins lazily import optional backends (yara, capstone, pyarrow, leechcore)
# that are not build deps, so exclude them; the import check still covers the
# core framework and the CLI entry points.
%pyproject_check_import -e 'volatility3.framework.plugins*'

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/vol
%{_bindir}/volshell

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.28.2-1
- Initial crosscut package of Volatility 3 2.28.2
