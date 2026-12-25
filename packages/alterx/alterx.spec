Name:           alterx
Version:        0.1.0
Release:        1%{?dist}
Summary:        Fast and customizable subdomain wordlist generator

License:        MIT
URL:            https://github.com/projectdiscovery/alterx
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
alterx is a subdomain permutation and wordlist generator that creates candidate subdomains from patterns for use with DNS brute-force and resolution tools.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o alterx ./cmd/alterx

%install
install -Dpm 0755 alterx %{buildroot}%{_bindir}/alterx

%check
./alterx -version 2>&1 | grep -qiE 'alterx|0.1.0'

%files
%license LICENSE
%doc README.md
%{_bindir}/alterx

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.1.0-1
- Initial crosscut package of alterx 0.1.0
