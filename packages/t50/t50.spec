Name:           t50
Version:        5.8.7c
Release:        1%{?dist}
Summary:        Fast multi-protocol network packet injector / stress testing tool

License:        GPL-2.0-or-later
URL:            https://gitlab.com/fredericopissarra/t50
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/-/archive/v%{version}/t50-v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  gzip

# Upstream Makefile links with -s (symbols stripped), so there is no debuginfo
# to extract; disable the debug package to avoid an empty debugsource list.
%global debug_package %{nil}

%description
T50 (Sukhoi PAK FA Mixed Packet Injector) is a fast network stress testing
tool able to inject TCP, UDP, ICMP, IGMP, EGP, GRE, RSVP, IPSEC, EIGRP, OSPF,
RIP, DCCP and other protocol packets. It can send a flood of several protocols
simultaneously and is used to assess the resilience of network infrastructure.

%prep
%autosetup -n %{name}-v%{version}

%build
# Upstream Makefile defines its own CFLAGS and selects flags per architecture;
# it builds the binary into bin/t50. CC defaults to the toolchain's cc.
make CC=gcc

%install
# The upstream `make install` requires root and installs setuid into /sbin;
# install the artefacts into the buildroot by hand instead (non-setuid: run
# via sudo, as raw sockets need privilege).
install -Dpm 0755 bin/t50 %{buildroot}%{_sbindir}/t50
install -Dpm 0644 doc/t50.8 %{buildroot}%{_mandir}/man8/t50.8

%files
%license LICENSE
%doc README.md doc/README.modules
%{_sbindir}/t50
%{_mandir}/man8/t50.8*

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 5.8.7c-1
- Initial package of t50 v5.8.7c
