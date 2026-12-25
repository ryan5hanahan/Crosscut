Name:           naabu
Version:        2.8.0
Release:        1%{?dist}
Summary:        Fast and reliable port scanner for attack surface discovery

License:        MIT
URL:            https://github.com/projectdiscovery/naabu
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26
BuildRequires:  gcc
# naabu's SYN/raw scanner links gopacket/pcap (cgo), always built on Linux.
BuildRequires:  libpcap-devel
# libpcap.so runtime dep is picked up automatically from the cgo-linked binary.

%global debug_package %{nil}

%description
naabu is a port scanner written in Go that enumerates valid ports for hosts
in a fast and reliable manner, supporting SYN, CONNECT and UDP scans with a
simple interface suited to attack-surface discovery pipelines.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=1
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/naabu

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE 'naabu|%{version}'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.8.0-1
- Initial package of ProjectDiscovery naabu v2.8.0
