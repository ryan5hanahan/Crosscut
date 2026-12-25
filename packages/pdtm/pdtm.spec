Name:           pdtm
Version:        0.1.5
Release:        1%{?dist}
Summary:        ProjectDiscovery open-source tool manager

License:        MIT
URL:            https://github.com/projectdiscovery/pdtm
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
pdtm is the ProjectDiscovery tool manager, a CLI to install, update and manage the suite of ProjectDiscovery reconnaissance tools.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o pdtm ./cmd/pdtm

%install
install -Dpm 0755 pdtm %{buildroot}%{_bindir}/pdtm

%check
./pdtm -version 2>&1 | grep -qiE 'pdtm|0.1.5'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/pdtm

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.1.5-1
- Initial crosscut package of pdtm 0.1.5
