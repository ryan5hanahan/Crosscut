Name:           proxify
Version:        0.0.16
Release:        1%{?dist}
Summary:        Swiss army knife HTTP/HTTPS intercepting proxy

License:        MIT
URL:            https://github.com/projectdiscovery/proxify
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
proxify is a portable proxy for capturing, manipulating and replaying HTTP and
HTTPS traffic. It supports TLS interception, request/response dumping to disk,
upstream SOCKS5/HTTP proxy chaining and match/replace rules, making it useful
for traffic analysis during security testing.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} ./cmd/proxify

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE 'proxify|%{version}' || ./%{name} -h >/dev/null 2>&1

%files
%license LICENSE.MD
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.16-1
- Initial package of ProjectDiscovery proxify v0.0.16
