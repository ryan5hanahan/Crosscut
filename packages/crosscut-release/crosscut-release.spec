Name:           crosscut-release
Version:        45
Release:        2%{?dist}
Summary:        Distribution image identity for crosscut

# Data-only identity package. Artwork/branding is the trademark-free generic
# set, never Fedora or Kali/OffSec marks [L1, L2].
License:        MIT
BuildArch:      noarch

Source0:        os-release.in
Source1:        crosscut-release-theme

# Project artwork: os-release LOGO=crosscut, the hicolor icon shipped by
# crosscut-artwork [L1].
Requires:       crosscut-artwork

# crosscut IS the image identity. On Fedora 45 os-release cannot be layered on
# top of another release package: fedora-release-common requires an exactly
# versioned fedora-release-identity (= 45-NN), so a third party cannot satisfy
# it, and generic-release monolithically owns /usr/lib/os-release and drags
# itself back in through generic-release-common -> generic-release-variant
# (all verified with dnf repoquery in crosscut-builder:45). So, exactly like
# generic-release, crosscut-release is a self-contained identity that REPLACES
# the stock fedora-release / generic-release stack and owns both os-release
# files itself. Artwork is the trademark-free generic set [L1, L2].
# dnf derives $releasever from the version on the `system-release` provide, so it
# MUST be bare (like upstream fedora-release) — `= %{version}-%{release}` makes
# $releasever expand to e.g. 45-1.fc45, 404-ing every metalink URL (dnf update
# fails). The releasever itself comes from the parenthesised system-release(45).
Provides:       system-release
Provides:       system-release(%{version})
Provides:       redhat-release = %{version}-%{release}
Provides:       fedora-release-identity = %{version}-%{release}
# Only one release/identity package may own os-release; displace the others.
Conflicts:      system-release
Conflicts:      fedora-release
Conflicts:      fedora-release-identity
Conflicts:      generic-release

%description
Distribution image identity for crosscut: os-release overrides
(ID=crosscut, ID_LIKE=fedora, VERSION_CODENAME=crosscut) delivered as
/usr/lib/os-release, plus a theme hook. Ships no defaults, repositories,
services or other configuration.

%prep
# nothing to unpack

%build
# nothing to build

%install
install -d %{buildroot}%{_prefix}/lib
sed 's/@VERSION@/%{version}/g' %{SOURCE0} > %{buildroot}%{_prefix}/lib/os-release
# /etc/os-release takes precedence over /usr/lib/os-release and is what systemd
# reads; ship it as the standard relative symlink so the identity resolves.
install -d %{buildroot}%{_sysconfdir}
ln -s ../usr/lib/os-release %{buildroot}%{_sysconfdir}/os-release
# We replaced the fedora-release stack that owned /etc/system-release, but
# grub2-mkconfig (and legacy tooling) read it for the distro name — so ship it,
# with /etc/redhat-release as the usual compat symlink. [image bootloader fix]
echo 'crosscut release %{version} (crosscut)' > %{buildroot}%{_sysconfdir}/system-release
ln -s system-release %{buildroot}%{_sysconfdir}/redhat-release
install -d %{buildroot}%{_datadir}/%{name}
install -p -m 0644 %{SOURCE1} %{buildroot}%{_datadir}/%{name}/theme

%check
# Identity must track the package version and name [guard].
grep -qx 'ID=crosscut' %{buildroot}%{_prefix}/lib/os-release
grep -qx 'VERSION_ID=%{version}' %{buildroot}%{_prefix}/lib/os-release

%files
%{_prefix}/lib/os-release
%{_sysconfdir}/os-release
%{_sysconfdir}/system-release
%{_sysconfdir}/redhat-release
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/theme

%changelog
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-2
- Fix dnf update: provide bare `system-release` (not `= %{version}-%{release}`)
  so $releasever resolves to 45, not 45-1.fc45 (which 404'd every metalink).

* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial crosscut image identity: os-release (ID=crosscut) + theme hook
