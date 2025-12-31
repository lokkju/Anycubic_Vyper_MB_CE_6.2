#!/bin/bash
# Helper script for building Anycubic Vyper CE firmware using Dagger
#
# Usage:
#   ./build.sh                  - Build default variant (LA_CJ_IS, 4x4)
#   ./build.sh single           - Build a single variant with options
#   ./build.sh all              - Build all standard release variants
#   ./build.sh list             - List available variants
#
# Examples:
#   ./build.sh single --variant=VYPER_BUILD_LA_JD_IS --grid-size=7
#   ./build.sh single --all-metal-hotend=true --fan-slowdown=true
#   ./build.sh all

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# Check if dagger is installed
if ! command -v dagger &> /dev/null; then
    echo "Error: Dagger CLI is not installed."
    echo "Install it with: curl -fsSL https://dl.dagger.io/dagger/install.sh | sh"
    exit 1
fi

case "${1:-single}" in
    single)
        shift || true
        echo "Building single firmware variant..."
        dagger call -m ./dagger --source=. build-named "$@" export --path=./output
        echo "Firmware exported to ./output/"
        ;;
    all)
        echo "Building all standard variants..."
        dagger call -m ./dagger --source=. build-all-standard export --path=./output
        echo "All firmware variants exported to ./output/"
        ;;
    list)
        dagger call -m ./dagger --source=. list-variants
        ;;
    help|--help|-h)
        echo "Anycubic Vyper CE Firmware Builder (Dagger)"
        echo ""
        echo "Usage:"
        echo "  ./build.sh [command] [options]"
        echo ""
        echo "Commands:"
        echo "  single    Build a single firmware variant (default)"
        echo "  all       Build all standard release variants"
        echo "  list      List available build variants"
        echo "  help      Show this help message"
        echo ""
        echo "Options for 'single' command:"
        echo "  --variant=NAME           Build variant (default: VYPER_BUILD_LA_CJ_IS)"
        echo "  --grid-size=N            Mesh grid size, 4 or 7 (default: 4)"
        echo "  --all-metal-hotend=BOOL  Enable all-metal hotend (default: false)"
        echo "  --fan-slowdown=BOOL      Enable adaptive fan slowing (default: true)"
        echo "  --nozzle-homing=BOOL     Use nozzle sensor for Z homing (default: false)"
        echo ""
        echo "Examples:"
        echo "  ./build.sh single --variant=VYPER_BUILD_LA_JD_IS --grid-size=7"
        echo "  ./build.sh single --all-metal-hotend=true"
        echo "  ./build.sh all"
        ;;
    *)
        echo "Unknown command: $1"
        echo "Run './build.sh help' for usage information."
        exit 1
        ;;
esac
