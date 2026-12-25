Name:           cdncheck
Version:        1.4.0
Release:        1%{?dist}
Summary:        Detect CDN, WAF and cloud provider ranges for IPs

License:        MIT
URL:            https://github.com/projectdiscovery/cdncheck
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
cdncheck is a tool and library for identifying whether a given IP address or host belongs to a known CDN, WAF or cloud provider, helping triage scan results.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o cdncheck ./cmd/cdncheck

%install
install -Dpm 0755 cdncheck %{buildroot}%{_bindir}/cdncheck

%check
./cdncheck -version 2>&1 | grep -qiE 'cdncheck|1.4.0'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/cdncheck

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.4.0-1
- Initial crosscut package of cdncheck 1.4.0
