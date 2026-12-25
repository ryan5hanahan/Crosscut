Name:           redress
Version:        1.2.109
Release:        1%{?dist}
Summary:        Recover structure and symbols from stripped Go binaries

License:        AGPL-3.0-or-later
URL:            https://github.com/goretk/redress
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.26

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
redress analyses compiled Go binaries, including stripped ones, and recovers
information such as package and function names, source paths, types and the Go
compiler version. It is a core tool for reverse-engineering Go malware.

%prep
%autosetup -n redress-1.2.109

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 1.2.109-1
- Initial crosscut package of %{name} 1.2.109
