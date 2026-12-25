Name:           urlfinder
Version:        0.0.3
Release:        1%{?dist}
Summary:        Passively gather URLs for a target from online sources

License:        MIT
URL:            https://github.com/projectdiscovery/urlfinder
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
urlfinder is a passive URL discovery tool that collects known URLs for a target domain from multiple online sources for reconnaissance and crawling.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o urlfinder ./cmd/urlfinder

%install
install -Dpm 0755 urlfinder %{buildroot}%{_bindir}/urlfinder

%check
./urlfinder -version 2>&1 | grep -qiE 'urlfinder|0.0.3'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/urlfinder

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.3-1
- Initial crosscut package of urlfinder 0.0.3
