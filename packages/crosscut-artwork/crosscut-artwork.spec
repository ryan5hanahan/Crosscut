Name:           crosscut-artwork
Version:        45
Release:        1%{?dist}
Summary:        Logo and desktop artwork for crosscut

# Project artwork (Crosscut icon + "Crosscut Cascades" wallpaper). License is
# the project's own artwork license; MIT placeholder to match the crosscut-*
# packages until one is assigned (see the artwork README).
License:        MIT
BuildArch:      noarch

# Pre-staged overlay tree (usr/share/{icons,backgrounds,gnome-background-
# properties,glib-2.0/schemas}); mock copies only this package dir as sources.
Source0:        crosscut-artwork-data.tar.gz
# XFCE default backdrop for new users (crosscut is an Xfce spin, not GNOME, so
# the GNOME gschema override alone won't set the default desktop background).
Source1:        xfce4-desktop.xml

# Compiling the GSettings override needs the schema toolchain present on-target.
Requires:       glib2
Requires(post): glib2
Requires(post): hicolor-icon-theme

%description
Crosscut branding: the hicolor "crosscut" application icon (SVG master +
16–256px PNG exports) used for os-release LOGO and the project launcher, and
the "Crosscut Cascades" wallpaper installed and registered with the desktop
background picker. On Xfce, new users get Crosscut Cascades as the default
backdrop via /etc/skel; a per-user choice later takes precedence.

%prep
%setup -q -c -T
tar xzf %{SOURCE0}

%build
# Nothing to compile.

%install
# Merge the overlay tree into the image root as the artwork README specifies.
cp -a usr %{buildroot}/
find %{buildroot}%{_datadir} -type d -exec chmod 0755 {} +
find %{buildroot}%{_datadir} -type f -exec chmod 0644 {} +

# Xfce default backdrop for fresh profiles.
install -D -m 0644 %{SOURCE1} \
  %{buildroot}%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml

%check
# Icon the LOGO/launchers reference must be present, and the wallpaper the
# background default points at must exist [guard].
test -f %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/crosscut.svg
test -f %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/crosscut.png
test -f %{buildroot}%{_datadir}/backgrounds/crosscut/crosscut-cascades.png
grep -q crosscut-cascades.png \
  %{buildroot}%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml

%post
glib-compile-schemas %{_datadir}/glib-2.0/schemas &>/dev/null || :
touch --no-create %{_datadir}/icons/hicolor &>/dev/null || :
gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :

%postun
glib-compile-schemas %{_datadir}/glib-2.0/schemas &>/dev/null || :

%files
%{_datadir}/icons/hicolor/*/apps/crosscut.png
%{_datadir}/icons/hicolor/scalable/apps/crosscut.svg
%dir %{_datadir}/backgrounds/crosscut
%{_datadir}/backgrounds/crosscut/crosscut-cascades.png
%{_datadir}/gnome-background-properties/crosscut.xml
%{_datadir}/glib-2.0/schemas/90_crosscut.gschema.override
%dir %{_sysconfdir}/skel/.config/xfce4
%dir %{_sysconfdir}/skel/.config/xfce4/xfconf
%dir %{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml
%{_sysconfdir}/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml

%changelog
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial: Crosscut icon (hicolor) + Crosscut Cascades wallpaper, Xfce default
