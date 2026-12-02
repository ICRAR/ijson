#!/bin/sh

install_unix() {
	mkdir cextern/yajl/build; cd cextern/yajl/build
	cmake .. -DCMAKE_C_FLAGS="-O3"
	make all -j 4
	make install
}

install_macos() {
	# Wheel tests can run as either architecture on the same runner.
	: "${RUNNER_TEMP:?RUNNER_TEMP must name a temporary directory}"
	cmake -S cextern/yajl -B "$RUNNER_TEMP/yajl-build" \
		-DCMAKE_C_FLAGS="-O3" \
		-DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
		-DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" \
		-DCMAKE_INSTALL_PREFIX="$RUNNER_TEMP/yajl"
	cmake --build "$RUNNER_TEMP/yajl-build" --parallel 4
	cmake --install "$RUNNER_TEMP/yajl-build"
}

OS="`uname -s`"
echo "Building libyajl on $OS"
case "$OS" in
	MSYS_*|MINGW_*)
		echo "No extra step required in Windows"
		;;
	Darwin)
		if [ -n "${RUNNER_TEMP:-}" ]; then
			set -e
			install_macos
		else
			echo "No extra step required outside GitHub Actions"
		fi
		;;
	Linux)
		install_unix
		;;
esac

