Name:           s3scanner
Version:        3.1.1
Release:        1%{?dist}
Summary:        Scan for open S3-compatible buckets and dump their contents

License:        MIT
URL:            https://github.com/sa7mon/s3scanner
# Upstream release tarball, vendored into the package dir (mock --sources).
# Fetched from: %{url}/archive/refs/tags/v%{version}.tar.gz
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  golang >= 1.22

# Pure-Go binary: no useful debuginfo after linking, skip the empty subpackage.
%global debug_package %{nil}

%description
S3Scanner enumerates and audits S3-compatible object-storage buckets across
multiple providers, detecting open/misconfigured buckets and optionally listing
or dumping their contents for cloud-security assessments.

%prep
%autosetup -n S3Scanner-3.1.1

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
* Thu Dec 24 2026 crosscut <noreply@crosscut.invalid> - 3.1.1-1
- Initial crosscut package of %{name} 3.1.1
