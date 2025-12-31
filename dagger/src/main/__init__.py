"""
Dagger module for building Anycubic Vyper Community Edition firmware.

This module provides functions to build firmware variants using PlatformIO
in a containerized environment.
"""

import dagger
from dagger import dag, function, object_type, field, Directory, File
from typing import Annotated
from enum import Enum


# Available build variants
BUILD_VARIANTS = [
    "VYPER_BUILD_CJ",
    "VYPER_BUILD_CJ_IS",
    "VYPER_BUILD_LA_JD",
    "VYPER_BUILD_LA_CJ",
    "VYPER_BUILD_LA_JD_T",
    "VYPER_BUILD_LA_CJ_T",
    "VYPER_BUILD_LA_JD_TE",
    "VYPER_BUILD_LA_CJ_TE",
    "VYPER_BUILD_LA_JD_IS",
    "VYPER_BUILD_LA_CJ_IS",
    "VYPER_BUILD_LA_JD_IS_T",
    "VYPER_BUILD_LA_CJ_IS_T",
    "VYPER_BUILD_LA_JD_IS_TE",
    "VYPER_BUILD_LA_CJ_IS_TE",
]

# Default build environment
DEFAULT_ENV = "STM32F103RET6_ac_tri_f1"


@object_type
class VyperFirmware:
    """Dagger module for building Anycubic Vyper CE firmware."""

    source: Directory = field()

    @function
    def base_container(self) -> dagger.Container:
        """
        Create a base container with PlatformIO installed.

        Returns a container with Python 3.9 and PlatformIO ready for building.
        """
        return (
            dag.container()
            .from_("python:3.9-bookworm")
            .with_exec(["pip", "install", "--upgrade", "pip"])
            .with_exec(["pip", "install", "-U", "platformio", "PyYaml"])
            .with_exec(["pio", "pkg", "update", "--global"])
        )

    @function
    def build_container(
        self,
        variant: Annotated[str, "Build variant (e.g., VYPER_BUILD_LA_CJ_IS)"] = "VYPER_BUILD_LA_CJ_IS",
        grid_size: Annotated[int, "Mesh grid size (4 or 7)"] = 4,
        all_metal_hotend: Annotated[bool, "Enable all-metal hotend support (300C max)"] = False,
        fan_slowdown: Annotated[bool, "Enable adaptive fan slowing on temp drop"] = True,
        nozzle_homing: Annotated[bool, "Use nozzle sensor for Z homing"] = False,
    ) -> dagger.Container:
        """
        Create a build container with the firmware source and configuration applied.

        Args:
            variant: The build variant to use (default: VYPER_BUILD_LA_CJ_IS)
            grid_size: Mesh bed leveling grid size, 4 or 7 (default: 4)
            all_metal_hotend: Enable all-metal hotend mode (default: False)
            fan_slowdown: Enable adaptive fan slowing (default: True)
            nozzle_homing: Use nozzle sensor for Z homing (default: False)

        Returns:
            A container ready to build the firmware.
        """
        # Generate the sed commands to configure the build
        config_commands = self._generate_config_commands(
            variant=variant,
            grid_size=grid_size,
            all_metal_hotend=all_metal_hotend,
            fan_slowdown=fan_slowdown,
            nozzle_homing=nozzle_homing,
        )

        container = (
            self.base_container()
            .with_directory("/code", self.source)
            .with_workdir("/code")
        )

        # Apply configuration changes
        for cmd in config_commands:
            container = container.with_exec(["sh", "-c", cmd])

        return container

    def _generate_config_commands(
        self,
        variant: str,
        grid_size: int,
        all_metal_hotend: bool,
        fan_slowdown: bool,
        nozzle_homing: bool,
    ) -> list[str]:
        """Generate sed commands to configure the firmware build."""
        commands = []
        config_file = "Marlin/Configuration.h"

        # First, comment out all variant defines
        for v in BUILD_VARIANTS:
            commands.append(
                f"sed -i 's/^#define {v}.*$/\\/\\/#define {v}/' {config_file}"
            )

        # Enable the selected variant
        commands.append(
            f"sed -i 's/^\\/\\/*#define {variant}.*$/#define {variant}/' {config_file}"
        )

        # Set grid size
        commands.append(
            f"sed -i 's/^#define GRID_MAX_POINTS_X.*$/#define GRID_MAX_POINTS_X {grid_size}/' {config_file}"
        )

        # Configure ALL_METAL_HOTEND
        if all_metal_hotend:
            commands.append(
                f"sed -i 's/^\\/\\/*#define ALL_METAL_HOTEND.*$/#define ALL_METAL_HOTEND/' {config_file}"
            )
        else:
            commands.append(
                f"sed -i 's/^#define ALL_METAL_HOTEND.*$/\\/\\/#define ALL_METAL_HOTEND/' {config_file}"
            )

        # Configure SLOWDOWN_FAN_ON_TEMPDROP
        if fan_slowdown:
            commands.append(
                f"sed -i 's/^\\/\\/*#define SLOWDOWN_FAN_ON_TEMPDROP.*$/#define SLOWDOWN_FAN_ON_TEMPDROP/' {config_file}"
            )
        else:
            commands.append(
                f"sed -i 's/^#define SLOWDOWN_FAN_ON_TEMPDROP.*$/\\/\\/#define SLOWDOWN_FAN_ON_TEMPDROP/' {config_file}"
            )

        # Configure VYPER_NOZZLE_HOMING
        if nozzle_homing:
            commands.append(
                f"sed -i 's/^\\/\\/*#define VYPER_NOZZLE_HOMING.*$/#define VYPER_NOZZLE_HOMING/' {config_file}"
            )
        else:
            commands.append(
                f"sed -i 's/^#define VYPER_NOZZLE_HOMING.*$/\\/\\/#define VYPER_NOZZLE_HOMING/' {config_file}"
            )

        return commands

    @function
    async def build(
        self,
        variant: Annotated[str, "Build variant (e.g., VYPER_BUILD_LA_CJ_IS)"] = "VYPER_BUILD_LA_CJ_IS",
        grid_size: Annotated[int, "Mesh grid size (4 or 7)"] = 4,
        all_metal_hotend: Annotated[bool, "Enable all-metal hotend support (300C max)"] = False,
        fan_slowdown: Annotated[bool, "Enable adaptive fan slowing on temp drop"] = True,
        nozzle_homing: Annotated[bool, "Use nozzle sensor for Z homing"] = False,
        env: Annotated[str, "PlatformIO environment to build"] = DEFAULT_ENV,
    ) -> File:
        """
        Build a single firmware variant and return the firmware binary.

        Args:
            variant: The build variant to use (default: VYPER_BUILD_LA_CJ_IS)
            grid_size: Mesh bed leveling grid size, 4 or 7 (default: 4)
            all_metal_hotend: Enable all-metal hotend mode (default: False)
            fan_slowdown: Enable adaptive fan slowing (default: True)
            nozzle_homing: Use nozzle sensor for Z homing (default: False)
            env: PlatformIO environment (default: STM32F103RET6_ac_tri_f1)

        Returns:
            The compiled firmware binary file (.bin).
        """
        container = self.build_container(
            variant=variant,
            grid_size=grid_size,
            all_metal_hotend=all_metal_hotend,
            fan_slowdown=fan_slowdown,
            nozzle_homing=nozzle_homing,
        )

        # Build the firmware
        result = await (
            container
            .with_exec(["pio", "run", "-e", env])
            .file(f".pio/build/{env}/firmware.bin")
        )

        return result

    @function
    async def build_named(
        self,
        variant: Annotated[str, "Build variant (e.g., VYPER_BUILD_LA_CJ_IS)"] = "VYPER_BUILD_LA_CJ_IS",
        grid_size: Annotated[int, "Mesh grid size (4 or 7)"] = 4,
        all_metal_hotend: Annotated[bool, "Enable all-metal hotend support (300C max)"] = False,
        fan_slowdown: Annotated[bool, "Enable adaptive fan slowing on temp drop"] = True,
        nozzle_homing: Annotated[bool, "Use nozzle sensor for Z homing"] = False,
        env: Annotated[str, "PlatformIO environment to build"] = DEFAULT_ENV,
    ) -> Directory:
        """
        Build firmware and return a directory with a descriptively named binary.

        The output file is named based on the build configuration, e.g.:
        main_board_LA_CJ_IS_4x4.bin or main_board_LA_JD_IS_7x7_AllMetalHotend_FSD.bin

        Args:
            variant: The build variant to use
            grid_size: Mesh bed leveling grid size (4 or 7)
            all_metal_hotend: Enable all-metal hotend mode
            fan_slowdown: Enable adaptive fan slowing
            nozzle_homing: Use nozzle sensor for Z homing
            env: PlatformIO environment

        Returns:
            A directory containing the named firmware binary.
        """
        firmware = await self.build(
            variant=variant,
            grid_size=grid_size,
            all_metal_hotend=all_metal_hotend,
            fan_slowdown=fan_slowdown,
            nozzle_homing=nozzle_homing,
            env=env,
        )

        # Generate descriptive filename
        filename = self._generate_filename(
            variant=variant,
            grid_size=grid_size,
            all_metal_hotend=all_metal_hotend,
            fan_slowdown=fan_slowdown,
        )

        return dag.directory().with_file(filename, firmware)

    def _generate_filename(
        self,
        variant: str,
        grid_size: int,
        all_metal_hotend: bool,
        fan_slowdown: bool,
    ) -> str:
        """Generate a descriptive filename for the firmware binary."""
        # Extract the variant suffix (e.g., LA_CJ_IS from VYPER_BUILD_LA_CJ_IS)
        variant_suffix = variant.replace("VYPER_BUILD_", "")

        parts = [f"main_board_{variant_suffix}", f"{grid_size}x{grid_size}"]

        if all_metal_hotend:
            parts.append("AllMetalHotend")
        if fan_slowdown:
            parts.append("FSD")

        return "_".join(parts) + ".bin"

    @function
    async def build_all_standard(self) -> Directory:
        """
        Build all standard firmware variants (LA_CJ_IS and LA_JD_IS with common options).

        This builds the same variants as the pre-built releases:
        - LA_CJ_IS and LA_JD_IS variants
        - 4x4 and 7x7 grid sizes
        - With and without AllMetalHotend
        - With and without FSD (Fan Slow Down)

        Returns:
            A directory containing all firmware binaries.
        """
        output = dag.directory()

        # Standard variants to build
        variants = ["VYPER_BUILD_LA_CJ_IS", "VYPER_BUILD_LA_JD_IS"]
        grid_sizes = [4, 7]

        for variant in variants:
            for grid_size in grid_sizes:
                # Base variant
                firmware_dir = await self.build_named(
                    variant=variant,
                    grid_size=grid_size,
                    all_metal_hotend=False,
                    fan_slowdown=False,
                )
                output = output.with_directory(".", firmware_dir)

                # With FSD
                firmware_dir = await self.build_named(
                    variant=variant,
                    grid_size=grid_size,
                    all_metal_hotend=False,
                    fan_slowdown=True,
                )
                output = output.with_directory(".", firmware_dir)

                # With AllMetalHotend
                firmware_dir = await self.build_named(
                    variant=variant,
                    grid_size=grid_size,
                    all_metal_hotend=True,
                    fan_slowdown=False,
                )
                output = output.with_directory(".", firmware_dir)

                # With AllMetalHotend + FSD
                firmware_dir = await self.build_named(
                    variant=variant,
                    grid_size=grid_size,
                    all_metal_hotend=True,
                    fan_slowdown=True,
                )
                output = output.with_directory(".", firmware_dir)

        return output

    @function
    async def build_variant_matrix(
        self,
        variants: Annotated[list[str], "List of variants to build"] = None,
        grid_sizes: Annotated[list[int], "List of grid sizes (4, 7)"] = None,
        include_all_metal: Annotated[bool, "Include all-metal hotend variants"] = True,
        include_fsd: Annotated[bool, "Include FSD variants"] = True,
    ) -> Directory:
        """
        Build a matrix of firmware variants with different options.

        Args:
            variants: List of variants to build (default: LA_CJ_IS, LA_JD_IS)
            grid_sizes: List of grid sizes (default: [4, 7])
            include_all_metal: Include all-metal hotend variants
            include_fsd: Include FSD (fan slowdown) variants

        Returns:
            A directory containing all requested firmware binaries.
        """
        if variants is None:
            variants = ["VYPER_BUILD_LA_CJ_IS", "VYPER_BUILD_LA_JD_IS"]
        if grid_sizes is None:
            grid_sizes = [4, 7]

        output = dag.directory()

        all_metal_options = [False, True] if include_all_metal else [False]
        fsd_options = [False, True] if include_fsd else [False]

        for variant in variants:
            for grid_size in grid_sizes:
                for all_metal in all_metal_options:
                    for fsd in fsd_options:
                        firmware_dir = await self.build_named(
                            variant=variant,
                            grid_size=grid_size,
                            all_metal_hotend=all_metal,
                            fan_slowdown=fsd,
                        )
                        output = output.with_directory(".", firmware_dir)

        return output

    @function
    def list_variants(self) -> str:
        """
        List all available build variants.

        Returns:
            A formatted string listing all available build variants.
        """
        lines = ["Available build variants:", ""]
        for v in BUILD_VARIANTS:
            lines.append(f"  - {v}")

        lines.extend([
            "",
            "Additional options:",
            "  - grid_size: 4 or 7 (mesh bed leveling grid)",
            "  - all_metal_hotend: true/false (raises max temp to 300C)",
            "  - fan_slowdown: true/false (adaptive fan slowing)",
            "  - nozzle_homing: true/false (Z homing with nozzle sensor)",
        ])

        return "\n".join(lines)
