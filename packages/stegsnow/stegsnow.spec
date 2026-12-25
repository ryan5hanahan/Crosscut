# "snow" whitespace steganography tool by Matthew Kwan. Distributions ship it
# as stegsnow to avoid clashing with other \"snow\" programs; we rename the
# binary and man page accordingly. Built directly with distro flags.
%global debug_package %{nil}
%global srcdir snow-20130616

Name:           stegsnow
Version:        20130616
Release:        1%{?dist}
Summary:        Conceal messages in the whitespace of text files (steganography)

License:        Apache-2.0
URL:            http://www.darkside.com.au/snow/
Source0:        http://www.darkside.com.au/snow/snow-%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  gcc

%description
stegsnow (the SNOW whitespace steganography tool) conceals messages in ASCII
text by appending tab and space sequences to the ends of lines. The hidden
content can additionally be encrypted with the built-in ICE cipher, so the
message is undetectable to a casual reader and unreadable without the key.

%prep
%autosetup -n %{srcdir}

%build
gcc %{optflags} %{build_ldflags} \
    -Wno-error=implicit-int -Wno-error=implicit-function-declaration \
    -Wno-error=incompatible-pointer-types -fcommon -std=gnu17 \
    -o stegsnow main.c encrypt.c ice.c compress.c encode.c

%install
install -Dpm 0755 stegsnow %{buildroot}%{_bindir}/stegsnow
install -Dpm 0644 snow.1 %{buildroot}%{_mandir}/man1/stegsnow.1

%files
%license COPYING
%doc README AUTHORS ChangeLog
%{_bindir}/stegsnow
%{_mandir}/man1/stegsnow.1*

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 20130616-1
- Initial package (SNOW whitespace steganography, built from source as stegsnow)
