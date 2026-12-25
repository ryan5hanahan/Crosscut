Name:           simplehttpserver
Version:        0.0.6
Release:        1%{?dist}
Summary:        Simple HTTP and TCP server with upload, TLS and request logging

License:        MIT
URL:            https://github.com/projectdiscovery/simplehttpserver
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
simplehttpserver is a Go replacement for Python's SimpleHTTPServer with
additional features such as file upload, basic auth, TLS, verbose request and
response logging and a configurable listen address, aimed at serving files
during security assessments.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/simplehttpserver

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE 'simplehttpserver|%{version}' || ./%{name} -h >/dev/null 2>&1

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.6-1
- Initial package of ProjectDiscovery simplehttpserver v0.0.6
