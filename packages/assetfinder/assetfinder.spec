Name:           assetfinder
Version:        0.1.1
Release:        1%{?dist}
Summary:        Find domains and subdomains related to a given domain

License:        MIT
URL:            https://github.com/tomnomnom/assetfinder
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
assetfinder finds domains and subdomains potentially related to a given domain using a variety of passive sources such as certificate transparency and public datasets.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
# Pre-modules tomnomnom tool: ships no go.mod. Sources are stdlib-only, so a
# bare module is enough to build with the modern toolchain.
go mod init github.com/tomnomnom/assetfinder
go build ${GOFLAGS} -ldflags "-s -w" -o assetfinder .

%install
install -Dpm 0755 assetfinder %{buildroot}%{_bindir}/assetfinder

%check
test -x ./assetfinder

%files
%license LICENSE
%doc README.md
%{_bindir}/assetfinder

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.1.1-1
- Initial crosscut package of assetfinder 0.1.1
