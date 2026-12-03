#!/bin/sh

install_unix() {
	mkdir cextern/yajl/build; cd cextern/yajl/build
	cmake .. -DCMAKE_C_FLAGS="-O3"
	make all -j 4
	make install
}

install_macos() {
	# Wheel tests can run as either architecture on the same runner.
	# A fresh build directory also supports local and concurrent wheel builds.
	build_dir="$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/ijson-yajl.XXXXXX")"
	cmake -S cextern/yajl -B "$build_dir" \
		-DCMAKE_C_FLAGS="-O3" \
		-DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
		-DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" \
		-DCMAKE_INSTALL_PREFIX=/usr/local
	cmake --build "$build_dir" --parallel 4
	sudo "$(command -v cmake)" --install "$build_dir"
}

OS="`uname -s`"
echo "Building libyajl on $OS"
case "$OS" in
	MSYS_*|MINGW_*)
		echo "No extra step required in Windows"
		;;
	Darwin)
		set -e
		install_macos
		;;
	Linux)
		install_unix
		;;
esac

