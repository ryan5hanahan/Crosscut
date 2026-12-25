Name:           interactsh
Version:        1.4.1
Release:        1%{?dist}
Summary:        Out-of-band interaction gathering server and client (OAST)

License:        MIT
URL:            https://github.com/projectdiscovery/interactsh
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26
BuildRequires:  gcc

%global debug_package %{nil}

%description
interactsh is an open source tool for detecting out-of-band interactions. It
is a platform designed to detect vulnerabilities that cause external
interactions, such as blind SQL injection, blind command injection, SSRF and
blind SSRF. It ships a client (interactsh-client) and a self-hostable server
(interactsh-server).

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o interactsh-client ./cmd/interactsh-client
go build ${GOFLAGS} -ldflags "-s -w" -o interactsh-server ./cmd/interactsh-server

%install
install -Dpm 0755 interactsh-client %{buildroot}%{_bindir}/interactsh-client
install -Dpm 0755 interactsh-server %{buildroot}%{_bindir}/interactsh-server

%check
./interactsh-client -version 2>&1 | grep -qiE 'interactsh|%{version}' || ./interactsh-client -h >/dev/null 2>&1

%files
%license LICENSE.md
%doc README.md
%{_bindir}/interactsh-client
%{_bindir}/interactsh-server

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 1.4.1-1
- Initial package of ProjectDiscovery interactsh v1.4.1 (client and server)
