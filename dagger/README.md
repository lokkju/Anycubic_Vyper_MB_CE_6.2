# Dagger Build System for Anycubic Vyper CE Firmware

This directory contains a [Dagger](https://dagger.io/) module for building the Anycubic Vyper Community Edition firmware in a containerized, reproducible environment.

## Prerequisites

Install the Dagger CLI:

```bash
curl -fsSL https://dl.dagger.io/dagger/install.sh | sh
```

Or see [Dagger installation docs](https://docs.dagger.io/install) for other methods.

## Quick Start

### Build Default Firmware

Build the default variant (LA_CJ_IS with 4x4 mesh):

```bash
./dagger/build.sh
```

Output will be in `./output/`.

### Build All Standard Variants

Build all variants matching the pre-built releases:

```bash
./dagger/build.sh all
```

### List Available Variants

```bash
./dagger/build.sh list
```

## Using Dagger Directly

You can also call the Dagger module directly for more control:

### Build a Single Variant

```bash
# Default build
dagger call -m ./dagger --source=. build --variant=VYPER_BUILD_LA_CJ_IS export --path=firmware.bin

# Custom configuration
dagger call -m ./dagger --source=. build \
  --variant=VYPER_BUILD_LA_JD_IS \
  --grid-size=7 \
  --all-metal-hotend=true \
  --fan-slowdown=true \
  export --path=firmware.bin
```

### Build with Descriptive Filename

```bash
dagger call -m ./dagger --source=. build-named \
  --variant=VYPER_BUILD_LA_CJ_IS \
  --grid-size=4 \
  export --path=./output
```

This creates a file like `main_board_LA_CJ_IS_4x4.bin`.

### Build All Standard Variants

```bash
dagger call -m ./dagger --source=. build-all-standard export --path=./output
```

### Build Custom Matrix

```bash
dagger call -m ./dagger --source=. build-variant-matrix \
  --variants='["VYPER_BUILD_LA_CJ_IS", "VYPER_BUILD_LA_JD_IS"]' \
  --grid-sizes='[4, 7]' \
  --include-all-metal=true \
  --include-fsd=true \
  export --path=./output
```

## Available Build Variants

| Variant | Description |
|---------|-------------|
| `VYPER_BUILD_CJ` | Classic Jerk only |
| `VYPER_BUILD_CJ_IS` | Classic Jerk + Input Shaping |
| `VYPER_BUILD_LA_JD` | Linear Advance + Junction Deviation |
| `VYPER_BUILD_LA_CJ` | Linear Advance + Classic Jerk |
| `VYPER_BUILD_LA_JD_T` | LA + JD + TMC2209 UART (all axes) |
| `VYPER_BUILD_LA_CJ_T` | LA + CJ + TMC2209 UART (all axes) |
| `VYPER_BUILD_LA_JD_TE` | LA + JD + E-stepper SoftSerial |
| `VYPER_BUILD_LA_CJ_TE` | LA + CJ + E-stepper SoftSerial |
| `VYPER_BUILD_LA_JD_IS` | LA + JD + Input Shaping |
| `VYPER_BUILD_LA_CJ_IS` | LA + CJ + Input Shaping (recommended) |
| `VYPER_BUILD_LA_JD_IS_T` | LA + JD + IS + TMC2209 UART |
| `VYPER_BUILD_LA_CJ_IS_T` | LA + CJ + IS + TMC2209 UART |
| `VYPER_BUILD_LA_JD_IS_TE` | LA + JD + IS + E-stepper SoftSerial |
| `VYPER_BUILD_LA_CJ_IS_TE` | LA + CJ + IS + E-stepper SoftSerial |

## Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `--grid-size` | 4 | Mesh bed leveling grid (4x4 or 7x7) |
| `--all-metal-hotend` | false | Raises max hotend temp from 260C to 300C |
| `--fan-slowdown` | true | Enables adaptive fan slowing on temp drop |
| `--nozzle-homing` | false | Use nozzle sensor for Z homing instead of dual Z sensors |

## Module Functions

The Dagger module exposes these functions:

- `build` - Build a single firmware variant, returns the `.bin` file
- `build-named` - Build firmware with a descriptive filename
- `build-all-standard` - Build all standard release variants (16 variants)
- `build-variant-matrix` - Build a custom matrix of variants
- `list-variants` - List all available build variants
- `base-container` - Get the base PlatformIO container (for debugging)
- `build-container` - Get a configured build container (for debugging)

## Output

Firmware binaries are named following this pattern:

```
main_board_{VARIANT}_{GRID}x{GRID}[_AllMetalHotend][_FSD].bin
```

Examples:
- `main_board_LA_CJ_IS_4x4.bin`
- `main_board_LA_JD_IS_7x7_AllMetalHotend_FSD.bin`

## Troubleshooting

### Cache Issues

Dagger caches build steps. To force a clean build:

```bash
dagger call -m ./dagger --source=. build --variant=VYPER_BUILD_LA_CJ_IS 2>&1
```

### View Build Logs

Add `-v` for verbose output:

```bash
dagger -v call -m ./dagger --source=. build export --path=firmware.bin
```

### Interactive Debugging

Get a shell in the build container:

```bash
dagger call -m ./dagger --source=. build-container terminal
```
