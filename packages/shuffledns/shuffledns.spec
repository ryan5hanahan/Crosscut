Name:           shuffledns
Version:        1.2.1
Release:        1%{?dist}
Summary:        massdns wrapper for subdomain enumeration and resolution

License:        MIT
URL:            https://github.com/projectdiscovery/shuffledns
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
shuffledns is a wrapper around massdns that enumerates valid subdomains using active brute-force and resolves them with wildcard handling and easy input-output.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o shuffledns ./cmd/shuffledns

%install
install -Dpm 0755 shuffledns %{buildroot}%{_bindir}/shuffledns

%check
./shuffledns -version 2>&1 | grep -qiE 'shuffledns|1.2.1'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/shuffledns

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.2.1-1
- Initial crosscut package of shuffledns 1.2.1
