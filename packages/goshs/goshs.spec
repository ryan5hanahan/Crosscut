Name:           goshs
Version:        2.1.9
Release:        1%{?dist}
Summary:        Simple, yet feature-rich HTTP(S) web server for file exchange

License:        MIT
URL:            https://github.com/patrickhener/goshs
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26
BuildRequires:  gcc

%global debug_package %{nil}

%description
goshs is a replacement for Python's SimpleHTTPServer. It allows uploading and
downloading of files, serving directories over HTTP and HTTPS with optional
basic auth and TLS, a clipboard and an embedded web interface, which makes it
a convenient tool for file exchange during penetration tests.

%prep
%autosetup -n %{name}-%{version}

%build
export GOFLAGS="-mod=mod -trimpath -buildmode=pie"
export CGO_ENABLED=0
export GOPATH="%{_builddir}/gopath"
export GOCACHE="%{_builddir}/gocache"
go build ${GOFLAGS} -ldflags "-s -w" -o %{name} .

%install
install -Dpm 0755 %{name} %{buildroot}%{_bindir}/%{name}

%check
./%{name} -v 2>&1 | grep -qiE 'goshs|%{version}' || ./%{name} --help >/dev/null 2>&1

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.1.9-1
- Initial package of goshs v2.1.9
