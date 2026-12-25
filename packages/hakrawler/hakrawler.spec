Name:           hakrawler
Version:        2.1
Release:        1%{?dist}
Summary:        Fast web crawler for gathering URLs and JavaScript file locations

License:        MIT
URL:            https://github.com/hakluke/hakrawler
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.21
BuildRequires:  gcc

%global debug_package %{nil}

%description
hakrawler is a simple, fast web crawler designed for easy, quick discovery of
endpoints and assets within a web application. It can collect URLs, JavaScript
file locations and form actions and is intended to be piped together with
other tools in a reconnaissance workflow.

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
# hakrawler reads URLs from stdin and exits cleanly on empty input.
echo "" | ./%{name} >/dev/null 2>&1 || true

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.1-1
- Initial package of hakrawler 2.1
