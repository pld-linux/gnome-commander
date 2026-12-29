Summary:	A GNOME filemanager similar to the Midnight Commander
Summary(pl.UTF-8):	Zarządca plików dla środowiska GNOME w stylu Midnight Commandera
Name:		gnome-commander
Version:	2.2.5
Release:	2
License:	GPL v2+
Group:		X11/Applications
Source0:	https://download.gnome.org/sources/gnome-commander/2.2/%{name}-%{version}.tar.xz
# Source0-md5:	64b6ad0a10f7276a6679ce4a2e8fd303
# cargo vendor-filterer --platform='*-unknown-linux-*' --tier=2
Source1:	%{name}-vendor-%{version}.tar.xz
# Source1-md5:	3e77d1f9322eed6a551e80757ab35324
Patch0:		%{name}-x32.patch
URL:		https://gcmd.github.io/
BuildRequires:	AppStream
BuildRequires:	cargo
BuildRequires:	docbook-dtd412-xml
BuildRequires:	docbook-dtd45-xml
BuildRequires:	gettext-tools >= 0.19.7
# tested but not used
#BuildRequires:	gi-docgen
BuildRequires:	glib2-devel >= 1:2.80
BuildRequires:	gtk4-devel >= 4.14
BuildRequires:	meson >= 0.59
BuildRequires:	ninja >= 1.5
BuildRequires:	pkgconfig
BuildRequires:	rpm-pythonprov
BuildRequires:	rpmbuild(macros) >= 2.042
BuildRequires:	rust >= 1.92
BuildRequires:	tar >= 1:1.22
BuildRequires:	vte-gtk4-devel >= 0.76
BuildRequires:	xz
BuildRequires:	yelp-tools
Requires(post,postun):	/sbin/ldconfig
Requires(post,postun):	glib2 >= 1:2.70.0
Requires:	glib2 >= 1:2.80
Requires:	gtk4 >= 4.14
# TODO
#Suggests:	python3-exifread
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
GNOME Commander is a filemanager that just like the classical Midnight
commander lets you do everything with the keyboard. It can perform all
standard fileoperations and some extra features like FTP support.

%description -l pl.UTF-8
GNOME Commander to zarządca plików, który podobnie do klasycznego
Midnight Commandera umożliwia pełną obsługę przy pomocy klawiatury.
Zapewnia wykonanie wszystkich typowych operacji na plikach, a także
kilka dodatkowych jak np. klienta FTP.

%prep
%setup -q -a1
%ifarch x32
%patch -P0 -p1
%endif

%{__sed} -i -e '1s,/usr/bin/env python3,%{__python3},' plugins/{archives,document-metadata,image-metadata,menu-scripts,multimedia-metadata}.py

# not executable, just classes to import - drop shebang
%{__sed} -i -e '1d' plugins/plugin_helper.py

# use offline registry
CARGO_HOME="$(pwd)/.cargo"

mkdir -p "$CARGO_HOME"
cat >$CARGO_HOME/config.toml <<EOF
[source.crates-io]
replace-with = 'vendored-sources'

[source.vendored-sources]
directory = '$PWD/vendor'
EOF

%build
%ifarch x32
export PKG_CONFIG_ALLOW_CROSS=1
%endif
%meson

%meson_build

%install
rm -rf $RPM_BUILD_ROOT

%ifarch x32
export PKG_CONFIG_ALLOW_CROSS=1
%endif
%meson_install

%find_lang %{name} --with-gnome

%clean
rm -rf $RPM_BUILD_ROOT

%post
%glib_compile_schemas

%postun
%glib_compile_schemas

%files -f %{name}.lang
%defattr(644,root,root,755)
%doc AUTHORS BUGS MAINTAINERS NEWS README.md
%attr(755,root,root) %{_bindir}/gnome-commander
%dir %{_datadir}/gnome-commander
%dir %{_datadir}/gnome-commander/plugins
%{_datadir}/glib-2.0/schemas/org.gnome.gnome-commander.enums.xml
%{_datadir}/glib-2.0/schemas/org.gnome.gnome-commander.gschema.xml
%{_datadir}/gnome-commander/plugins/plugin_helper.py
%attr(755,root,root) %{_datadir}/gnome-commander/plugins/archives.py
%attr(755,root,root) %{_datadir}/gnome-commander/plugins/document-metadata.py
%attr(755,root,root) %{_datadir}/gnome-commander/plugins/image-metadata.py
%attr(755,root,root) %{_datadir}/gnome-commander/plugins/multimedia-metadata.py
%{_datadir}/metainfo/org.gnome.gnome-commander.metainfo.xml
%{_desktopdir}/org.gnome.gnome-commander.desktop
%{_iconsdir}/hicolor/scalable/apps/gnome-commander.svg
%{_mandir}/man1/gnome-commander.1*
