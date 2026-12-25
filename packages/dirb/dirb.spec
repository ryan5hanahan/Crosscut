Name:           dirb
Version:        2.22
Release:        1%{?dist}
Summary:        Web content scanner that brute forces directories and files

License:        GPL-2.0-or-later
URL:            http://dirb.sourceforge.net/
# Upstream ships the release as dirb222.tar.gz (unpacks to dirb222/).
Source0:        https://downloads.sourceforge.net/project/dirb/dirb/%{version}/dirb222.tar.gz#/dirb-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libcurl-devel

%description
DIRB is a web content scanner. It looks for existing (and/or hidden) web
objects by launching a dictionary-based attack against a web server and
analysing the responses. It ships with a set of wordlists installed under
%{_datadir}/dirb/wordlists, which is the default location dirb searches.

%prep
# The upstream tarball stores its top directory without an execute bit
# (drw-rw-r--), so %%autosetup/%%setup cannot cd into it. Extract manually and
# restore sane permissions.
rm -rf dirb222
tar -xzf %{SOURCE0}
chmod -R u+rwX,go=rX dirb222
# The tarball also strips the execute bit from the build scripts themselves.
for f in configure install-sh missing depcomp mkinstalldirs; do
    [ -e "dirb222/$f" ] && chmod +x "dirb222/$f"
done

%build
cd dirb222
%configure
# 2014-era C: let modern GCC accept the legacy constructs it now rejects.
%make_build CFLAGS="%{optflags} -fcommon -fpermissive"

%install
cd dirb222
%make_install
install -d %{buildroot}%{_mandir}/man1
install -p -m 0644 dirb.1 %{buildroot}%{_mandir}/man1/dirb.1
# Wordlists are not installed by `make install`; dirb's compiled-in default is
# %{_datadir}/dirb/wordlists/common.txt, so place them exactly there.
install -d %{buildroot}%{_datadir}/dirb
cp -r wordlists %{buildroot}%{_datadir}/dirb/wordlists
# Tarball ships these group-writable and without sane perms; normalise.
find %{buildroot}%{_datadir}/dirb -type d -exec chmod 0755 {} +
find %{buildroot}%{_datadir}/dirb -type f -exec chmod 0644 {} +

%files
# No %%setup, so %%buildsubdir is unset; point doc/license at the extracted tree.
%license dirb222/LICENSE.txt
%doc dirb222/README.txt dirb222/docs/CHANGES.txt dirb222/docs/FAQ.txt dirb222/docs/TRICKS.txt
%{_bindir}/dirb
%{_bindir}/gendict
%{_bindir}/html2dic
%{_datadir}/dirb
%{_mandir}/man1/dirb.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 2.22-1
- Initial crosscut package of dirb 2.22 (upstream sourceforge dirb)
