Name:           bettercap
Version:        2.43.0
Release:        1%{?dist}
Summary:        Complete, modular, portable and easily extensible MITM framework

License:        GPL-3.0-only
URL:            https://github.com/bettercap/bettercap
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.25
BuildRequires:  gcc
BuildRequires:  pkgconfig
# cgo deps: gopacket/pcap -> libpcap, gousb -> libusb-1.0 (pkgconfig).
BuildRequires:  libpcap-devel
BuildRequires:  libusb1-devel
# libpcap.so / libusb-1.0.so runtime deps auto-detected from the cgo binary.

%global debug_package %{nil}

%description
bettercap is a powerful, modular and portable framework for network attacks and
monitoring, including WiFi, Bluetooth Low Energy, wireless HID hijacking and
Ethernet networks reconnaissance and man-in-the-middle attacks.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=1
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -h 2>&1 | grep -qi bettercap

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.43.0-1
- Initial package of bettercap v2.43.0
