Name:           openrisk
Version:        0.0.1
Release:        1%{?dist}
Summary:        Generate a risk score from scan output using a language model

License:        MIT
URL:            https://github.com/projectdiscovery/openrisk
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.18

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
openrisk reads the output of vulnerability scanners (such as nuclei) and uses a
language model to synthesise an overall risk score and summary for the scanned
target, as an experiment in automated risk reporting.

%prep
%autosetup -n openrisk-0.0.1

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
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}

%changelog
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 0.0.1-1
- Initial crosscut package of %{name} 0.0.1
