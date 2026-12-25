Name:           aix
Version:        0.0.5
Release:        1%{?dist}
Summary:        LLM-powered CLI for AI-assisted reconnaissance workflows

License:        MIT
URL:            https://github.com/projectdiscovery/aix
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
aix is a command-line interface by ProjectDiscovery for interacting with AI/LLM backends, usable as a building block in automated reconnaissance and bug-bounty pipelines.

%prep
%autosetup -n %{name}-%{version}

%build
# Pure-Go build; network-in-mock fetches modules (and toolchain if newer Go is
# required by go.mod). No cgo, so a static-ish PIE binary with no extra deps.
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o aix ./cmd/aix

%install
install -Dpm 0755 aix %{buildroot}%{_bindir}/aix

%check
./aix -version 2>&1 | grep -qiE 'aix|0.0.5'

%files
%license LICENSE.md
%doc README.md
%{_bindir}/aix

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 0.0.5-1
- Initial crosscut package of aix 0.0.5
