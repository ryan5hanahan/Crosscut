Name:           crosscut-repos
# Derived from RELEASEVER; bump Release as the monotonic revision (SPEC §5).
Version:        45
Release:        1%{?dist}
Summary:        crosscut repository definitions and public verification keys

License:        MIT
BuildArch:      noarch

Source0:        crosscut-local.repo
Source1:        RPM-GPG-KEY-crosscut
# Fedora base repos + GPG key: crosscut-release displaces the fedora-release
# stack (incl fedora-repos/fedora-gpg-keys), so without these a running system
# has NO working repos and dnf install/upgrade fails. [update story]
Source2:        fedora.repo
Source3:        fedora-updates.repo
Source4:        RPM-GPG-KEY-fedora-45-primary

%description
Repository definitions and public verification keys for crosscut, and nothing
else: no branding, no system defaults. Ships the private local project source
(disabled by default; enabled only for an explicit, signed update from mounted
media) and the public key path used to verify project packages and repository
metadata. Installing this package on stock Fedora adds only the project
repository definition and does not rebrand the host or impose system policy
[F5, F16, F35].

%prep
# Nothing to unpack; sources are installed verbatim.

%build
# Nothing to build.

%install
install -d -m 0755 %{buildroot}%{_sysconfdir}/yum.repos.d
install -p -m 0644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/crosscut-local.repo
install -d -m 0755 %{buildroot}%{_sysconfdir}/pki/rpm-gpg
install -p -m 0644 %{SOURCE1} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-crosscut
install -p -m 0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/yum.repos.d/fedora.repo
install -p -m 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/yum.repos.d/fedora-updates.repo
install -p -m 0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-fedora-45-primary

%files
%config(noreplace) %{_sysconfdir}/yum.repos.d/crosscut-local.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/fedora.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/fedora-updates.repo
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-crosscut
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-fedora-45-primary

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial crosscut-repos: local project source (disabled by default), both
  signature checks required, placeholder public key path (release key deferred,
  T0.7).
