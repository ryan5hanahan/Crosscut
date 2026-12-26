Name:           crosscut-artwork
Version:        45
Release:        2%{?dist}
Summary:        Logo and desktop artwork for crosscut

# Project artwork (Crosscut icon + "Crosscut Cascades" wallpaper). License is
# the project's own artwork license; MIT placeholder to match the crosscut-*
# packages until one is assigned (see the artwork README).
License:        MIT
BuildArch:      noarch

# Pre-staged overlay tree (usr/share/{icons,backgrounds,gnome-background-
# properties,glib-2.0/schemas}); mock copies only this package dir as sources.
Source0:        crosscut-artwork-data.tar.gz
# First-login backdrop setter (autostart). A static skel xfce4-desktop.xml can't
# cover every GPU/hypervisor monitor name (that was the VMware "default wallpaper"
# bug), so the shipped /usr/libexec/crosscut-backdrop sets it live for the real
# monitors; this .desktop runs it once per user from XDG autostart.
Source1:        crosscut-backdrop.desktop

# Compiling the GSettings override needs the schema toolchain present on-target.
Requires:       glib2
# /usr/libexec/crosscut-backdrop uses xfconf-query to set the backdrop live.
Requires:       xfconf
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

# First-login backdrop autostart (the libexec setter ships in the data overlay).
install -D -m 0644 %{SOURCE1} \
  %{buildroot}%{_sysconfdir}/xdg/autostart/crosscut-backdrop.desktop

%check
# Icon the LOGO/launchers reference must be present, and the wallpaper the
# background default points at must exist [guard].
test -f %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/crosscut.svg
test -f %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/crosscut.png
test -f %{buildroot}%{_datadir}/backgrounds/crosscut/crosscut-cascades.png
test -f %{buildroot}%{_datadir}/backgrounds/crosscut/crosscut-neon-canyon.png
test -x %{buildroot}%{_libexecdir}/crosscut-backdrop
grep -q crosscut-cascades.png %{buildroot}%{_libexecdir}/crosscut-backdrop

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
%{_datadir}/backgrounds/crosscut/*.png
%{_datadir}/gnome-background-properties/crosscut.xml
%{_datadir}/glib-2.0/schemas/90_crosscut.gschema.override
%{_libexecdir}/crosscut-backdrop
%{_sysconfdir}/xdg/autostart/crosscut-backdrop.desktop

%changelog
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-2
- Fix default backdrop not applying under VMware/other GPUs: replace the static
  skel xfce4-desktop.xml (hardcoded monitor names) with a first-login autostart
  (/usr/libexec/crosscut-backdrop) that sets the backdrop for the real monitors.
- Add 4 desktop background options: Alpine Ridge, Server Corridor, Storm Coast,
  Neon Canyon (registered in the background picker).
* Tue Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial: Crosscut icon (hicolor) + Crosscut Cascades wallpaper, Xfce default
