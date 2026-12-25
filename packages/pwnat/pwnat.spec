Name:           pwnat
Version:        0.3.0
Release:        1%{?dist}
Summary:        NAT-to-NAT tunnel that needs no port forwarding or DMZ setup

License:        GPL-3.0-or-later
URL:            https://github.com/samyk/pwnat
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make

%description
pwnat lets a client behind one NAT reach a server behind another NAT with no
port forwarding, no DMZ configuration and no third-party relay. The server
listens for ICMP echo replies and the client reaches it through a known fixed
host, tunnelling TCP or UDP over the connection.

%prep
%autosetup -n %{name}-%{version}

%build
# Keep the makefile's -D LINUX while substituting the distro's hardened flags.
make %{?_smp_mflags} CC=gcc \
    CFLAGS="%{optflags} -Wall -Wshadow -Wpointer-arith -Wwrite-strings -D LINUX" \
    LDFLAGS="%{build_ldflags}"

%install
install -Dpm 0755 pwnat %{buildroot}%{_bindir}/pwnat

%check
./pwnat --help 2>&1 | grep -qiF usage

%files
%license COPYING-pingtunnel
%doc README Changes manpage.txt
%{_bindir}/pwnat

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.3.0-1
- Initial crosscut package of samyk pwnat v0.3.0
