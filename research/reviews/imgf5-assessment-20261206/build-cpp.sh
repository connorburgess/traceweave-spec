#!/bin/bash
# usage: BUILD_DIR=<build dir> build-cpp.sh OUT FLAGS...
# BUILD_DIR holds the fetched upstream tree at te-9f627fb1/src. BRIDGE_SRC defaults to the
# bridge-stream.cpp next to this script. Paths may contain spaces.
set -euo pipefail
T=${BUILD_DIR:?set BUILD_DIR to the build directory}; S="$T/te-9f627fb1/src"
B=${BRIDGE_SRC:-"$(cd "$(dirname "$0")" && pwd)/bridge-stream.cpp"}
OUT=$1; shift
F=("$S/pdq/cpp/hashing/pdqhashing.cpp" "$S/pdq/cpp/hashing/torben.cpp" "$S/pdq/cpp/common/pdqhashtypes.cpp" "$S/pdq/cpp/downscaling/downscaling.cpp")
H=("$S/pdq/cpp/hashing/pdqhashing.h" "$S/pdq/cpp/hashing/torben.h" "$S/pdq/cpp/common/pdqhashtypes.h" "$S/pdq/cpp/common/pdqbasetypes.h" "$S/pdq/cpp/downscaling/downscaling.h" "$S/LICENSE")
nice -n 19 clang++ "$@" -Wall -I"$S" -o "$OUT" "$B" "${F[@]}"
shasum -a 256 "$OUT" "$B" "${F[@]}" "${H[@]}"
