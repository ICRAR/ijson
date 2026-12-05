#!/bin/sh

install_unix() {
	cd cextern/yajl
	mkdir build
	cmake . -B build -DCMAKE_C_FLAGS="-O3" "$@"
	cmake --build build --parallel 4
	if [ "$(id -u)" -eq 0 ]; then
		sudo=""
	else
		sudo="sudo"
	fi
	$sudo cmake --install build
}

OS="`uname -s`"
echo "Building libyajl on $OS"
case "$OS" in
	MSYS_*|MINGW_*)
		echo "No extra step required in Windows"
		;;
	Darwin)
		install_unix -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64"
		;;
	Linux)
		install_unix
		;;
esac

