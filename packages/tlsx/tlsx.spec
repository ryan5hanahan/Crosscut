Name:           tlsx
Version:        1.5.0
Release:        1%{?dist}
Summary:        Fast and configurable TLS grabber and analyzer

License:        MIT
URL:            https://github.com/projectdiscovery/tlsx
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
tlsx is a TLS data-gathering and analysis toolkit that collects certificate metadata, cipher and protocol information from hosts for reconnaissance.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o tlsx ./cmd/tlsx

%install
install -Dpm 0755 tlsx %{buildroot}%{_bindir}/tlsx

%check
./tlsx -version 2>&1 | grep -qiE 'tlsx|1.5.0'

%files
%license LICENSE
%doc README.md
%{_bindir}/tlsx

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.5.0-1
- Initial crosscut package of tlsx 1.5.0
