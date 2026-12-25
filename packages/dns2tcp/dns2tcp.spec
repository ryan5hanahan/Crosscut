Name:           dns2tcp
Version:        0.5.2
Release:        1%{?dist}
Summary:        Tunnel TCP connections over DNS to relay traffic through resolvers

License:        GPL-2.0-or-later
URL:            https://github.com/alex-sector/dns2tcp
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake

%description
dns2tcp relays TCP connections through a DNS server. A client (dns2tcpc) and
server (dns2tcpd) encapsulate an arbitrary TCP stream inside DNS requests and
responses, letting traffic pass networks where only DNS resolution is allowed.

%prep
%autosetup -n %{name}-%{version}
# Upstream ships a 2010-era configure that predates aarch64; regenerate it so
# config.sub recognises the build host.
autoreconf -fi

%build
# -fcommon: a header declares a global 'debug' as a tentative definition, which
# modern gcc's default -fno-common turns into multiple-definition link errors.
%configure CFLAGS="%{optflags} -fcommon"
%make_build

%install
%make_install

%check
%{buildroot}%{_bindir}/dns2tcpc -h 2>&1 | grep -qiE 'dns2tcp|usage|resource'

%files
%license LICENSE COPYING
%doc README README.md AUTHORS ChangeLog
%{_bindir}/dns2tcpc
%{_bindir}/dns2tcpd
%{_mandir}/man1/dns2tcpc.1*
%{_mandir}/man1/dns2tcpd.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.5.2-1
- Initial crosscut package of dns2tcp v0.5.2
