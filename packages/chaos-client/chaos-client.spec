Name:           chaos-client
Version:        0.5.2
Release:        1%{?dist}
Summary:        Client for the ProjectDiscovery Chaos subdomain dataset

License:        MIT
URL:            https://github.com/projectdiscovery/chaos-client
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
chaos-client (chaos) queries the ProjectDiscovery Chaos public DNS dataset to retrieve known subdomains for a target domain for reconnaissance.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o chaos ./cmd/chaos

%install
install -Dpm 0755 chaos %{buildroot}%{_bindir}/chaos

%check
./chaos -version 2>&1 | grep -qiE 'chaos|0.5.2'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/chaos

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.5.2-1
- Initial crosscut package of chaos-client 0.5.2
