Name:           nbtscan
Version:        1.7.2
Release:        1%{?dist}
Summary:        Scan networks for NetBIOS name and MAC address information

License:        GPL-2.0-or-later
URL:            https://github.com/resurrecting-open-source-projects/nbtscan
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake

%description
nbtscan is a program for scanning IP networks for NetBIOS name information.
It sends NetBIOS status queries to each address in a supplied range and lists
received information (IP address, NetBIOS computer name, logged-in user name
and MAC address) in human-readable form, useful for Windows network recon.

%prep
%autosetup -n %{name}-%{version}

%build
# git archive ships no generated configure; bootstrap autotools first.
autoreconf --install
%configure
%make_build

%install
%make_install

%files
%license COPYING
%doc README.md README ChangeLog
%{_bindir}/nbtscan
%{_mandir}/man1/nbtscan.1*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.7.2-1
- Initial crosscut package of nbtscan 1.7.2
