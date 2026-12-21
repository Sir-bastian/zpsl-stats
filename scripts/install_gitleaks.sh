#!/usr/bin/env bash
# Installs the gitleaks secret scanner (a ready-made program, no compiling needed)
# into ~/.local/bin, which is on your PATH in WSL/Ubuntu.
# The pre-commit hook needs it: without it, commits are blocked (safe default).
#
# Usage:  ./scripts/install_gitleaks.sh
set -o errexit

VERSION="8.30.1"   # keep in step with .github/workflows/ci.yml
case "$(uname -m)" in
    x86_64) ARCH="x64" ;;
    aarch64 | arm64) ARCH="arm64" ;;
    *) echo "Unsupported CPU type: $(uname -m)"; exit 1 ;;
esac

TARGET="$HOME/.local/bin"
mkdir -p "$TARGET"
URL="https://github.com/gitleaks/gitleaks/releases/download/v${VERSION}/gitleaks_${VERSION}_linux_${ARCH}.tar.gz"
echo "Downloading gitleaks ${VERSION}..."
curl -sSfL "$URL" | tar -xz -C "$TARGET" gitleaks
chmod +x "$TARGET/gitleaks"
"$TARGET/gitleaks" version
echo "Installed to $TARGET/gitleaks"
