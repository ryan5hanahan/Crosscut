Name:           netdiscover
Version:        0.21
Release:        1%{?dist}
Summary:        Active/passive network address scanner using ARP requests

License:        GPL-3.0-or-later
URL:            https://github.com/netdiscover-scanner/netdiscover
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libpcap-devel

%description
netdiscover is an active/passive network address scanner that uses ARP
requests to discover hosts, useful for reconnaissance on wireless or
switched networks without a DHCP server.

%prep
%setup -q

%build
# git archive ships no generated configure; bootstrap autotools first.
autoreconf --install
%configure
%make_build

%install
%make_install

%files
%license COPYING
%doc README.md AUTHORS NEWS
%{_sbindir}/netdiscover
%{_mandir}/man8/netdiscover.8*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.21-1
- Initial crosscut package of netdiscover 0.21
