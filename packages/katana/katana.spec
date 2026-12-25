Name:           katana
Version:        1.9.0
Release:        1%{?dist}
Summary:        Next-generation crawling and spidering framework

License:        MIT
URL:            https://github.com/projectdiscovery/katana
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26
BuildRequires:  gcc

%global debug_package %{nil}

%description
katana is a fast crawling and spidering framework with both a standard and a
headless (Chromium) crawl mode. It supports JavaScript parsing, form filling,
scope control and a wide range of output and filtering options, aimed at
collecting endpoints across modern web applications.

%prep
%autosetup -n %{name}-%{version}

%build
# katana's go.mod requires a newer Go toolchain than the base image may ship;
# GOTOOLCHAIN=auto lets the build fetch the matching toolchain over the network
# (mock runs with --enable-network).
export GOTOOLCHAIN=auto
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/katana

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE 'katana|%{version}' || ./%{name} -h >/dev/null 2>&1

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.9.0-1
- Initial package of ProjectDiscovery katana v1.9.0
