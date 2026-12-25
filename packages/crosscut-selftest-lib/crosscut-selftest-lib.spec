Name:           crosscut-selftest-lib
Version:        0
Release:        1%{?dist}
Summary:        Dependency-chain fixture library for the local repo self-test
License:        MIT
BuildArch:      noarch

%description
Throwaway fixture for T0.4: proves mock can build a package and that another
package can depend on it through the local repo. Not shipped in any profile.

%build
# nothing to build

%install
install -d %{buildroot}%{_datadir}/%{name}
printf 'crosscut_selftest_lib_ok() { echo lib-ok; }\n' \
    > %{buildroot}%{_datadir}/%{name}/lib.sh

%files
%{_datadir}/%{name}/lib.sh

%changelog
* Mon Dec 22 2026 crosscut <noreply@crosscut.invalid> - 0-1
- Initial self-test fixture
