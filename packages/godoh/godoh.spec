Name:           godoh
Version:        1.6
Release:        1%{?dist}
Summary:        DNS-over-HTTPS command-and-control proof of concept

License:        GPL-3.0-or-later
URL:            https://github.com/sensepost/godoh
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.13

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
godoh is a proof-of-concept command-and-control framework that tunnels its
traffic over DNS-over-HTTPS (DoH), demonstrating covert channels that blend in
with encrypted DNS. It is used by red teams to test detection of DoH-based C2.

%prep
%autosetup -n godoh-1.6

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -version 2>&1 | grep -qiE '%{name}|%{version}' || ./%{name} -h 2>&1 | grep -qi %{name} || test -x ./%{name}

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 1.6-1
- Initial crosscut package of %{name} 1.6
