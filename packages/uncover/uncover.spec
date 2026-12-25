Name:           uncover
Version:        1.2.1
Release:        1%{?dist}
Summary:        Discover exposed hosts via search engine APIs

License:        MIT
URL:            https://github.com/projectdiscovery/uncover
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
uncover quickly finds exposed hosts on the internet using the APIs of search engines such as Shodan, Censys and Fofa, feeding other reconnaissance tools.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o uncover ./cmd/uncover

%install
install -Dpm 0755 uncover %{buildroot}%{_bindir}/uncover

%check
./uncover -version 2>&1 | grep -qiE 'uncover|1.2.1'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/uncover

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.2.1-1
- Initial crosscut package of uncover 1.2.1
