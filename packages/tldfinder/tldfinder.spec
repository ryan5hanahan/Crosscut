Name:           tldfinder
Version:        0.0.2
Release:        1%{?dist}
Summary:        Discover related domains, TLDs and subdomains

License:        MIT
URL:            https://github.com/projectdiscovery/tldfinder
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
tldfinder is a tool for discovering an organisation's domains, root domains and TLD variations from a seed input for broad attack-surface mapping.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o tldfinder ./cmd/tldfinder

%install
install -Dpm 0755 tldfinder %{buildroot}%{_bindir}/tldfinder

%check
./tldfinder -version 2>&1 | grep -qiE 'tldfinder|0.0.2'

%files
%license LICENSE
%doc README.md
%{_bindir}/tldfinder

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.2-1
- Initial crosscut package of tldfinder 0.0.2
