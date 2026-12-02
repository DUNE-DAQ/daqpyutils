import sys
from pathlib import Path

import click
from daqpytools.logging.levels import logging_log_level_keys, logging_log_level_to_int
from daqpytools.logging.logger import get_daq_logger

from daqpyutils.repository_handling.utils import (
    make_files,
    make_subdirs,
    unpack_items,
    validate_compliance_with_naming_conventions,
)

template_path = Path(__file__).parent.parent / "templates"
log = get_daq_logger(
    logger_name="daqpyutils.create_python_dunedaq_package", rich_handler=True
)
template_variables: dict[str, str | bool] = {}


def summary_logging(package_name: str, needs_description: bool) -> None:
    """
    Log future actions to commission the created package into the DUNE-DAQ organization.

    Summarize the package creation, and the remaining tasks required to integrate the
    package with the DUNE-DAQ github oragnization.

    Args:
        package_name: The name of the package that was created.
        needs_description: A boolean indicating whether the package description was
            provided or not.

    Returns:
        None

    Raises:
        None
    """
    if needs_description:
        log.warning(
            "\tAdd a [bold green]package description[/bold green] in the pyproject.toml"
        )

    log.info(
        "[yellow]You have successfully created"
        "\nyour package %s. For next steps, please look at the \"What to Do"
        "\nAfter Running the Command\" section of the documentation at"
        "\nhttps://dune-daq-sw.readthedocs.io/en/latest/packages/daqpyutils/[/yellow]",
        package_name,
    )

@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("package-name", nargs=1, type=str)
@click.option(
    "-l",
    "--log-level",
    type=click.Choice(logging_log_level_keys, case_sensitive=False),
    default="INFO",
    help="Set the log level.",
)
@click.option(
    "-r",
    "--requirement",
    "requirements_tuple",
    type=str,
    multiple=True,
    help="Add a required package in the pyproject.toml (e.g. 'click')",
)
@click.option(
    "-rf",
    "--requirements-file",
    "requirements_file",
    type=str,
    multiple=False,  # If multiple are used in CLI, only the last instance is used.
    help=(
        "Define multiple required packages in the pyproject.toml"
        " by pointing to a requirements file "
        "(e.g. requirements.txt)."
    ),
)
@click.option(
    "-a",
    "--app-tuple",
    "applications_tuple",
    type=str,
    multiple=True,
    help="Create template scripts for applications to become available when installed",
)
@click.option(
    "-af",
    "--app-file",
    "applications_file",
    type=str,
    multiple=False,  # If multiple are used in CLI, only the last instance is used.
    help=(
        "Define applications for the pyproject.toml by pointing to a file containing a "
        "list of application names (e.g. applications.txt)."
    ),
)
@click.option(
    "-p",
    "--package-description",
    "package_description",
    type=str,
    help="Package description for the pyproject.toml.",
)
@click.option(
    "-s", "--strict", is_flag=True,
    help="Strict mode. Adds extra tooling and constraints for the power developer."
)
def main( # noqa: PLR0917, PLR0913
    package_name: str,
    log_level: str,
    requirements_tuple: tuple[str],
    requirements_file: str,
    applications_tuple: tuple[str],
    applications_file: str,
    package_description: str,
    strict: bool,
) -> None:
    """Create a new DUNE-DAQ Python package.

    This script generates much of the standard Python code for a new DUNE DAQ package.

    Usage:
        create_python_dunedaq_package <package_name>

    The directory from which you run this script must be empty, except for a possible
    git/version control subdirectory. It is recommended that you run this script from
    <your_release_root>/pythoncode, as this is where the python-only packages are
    expected to be located in the DUNE DAQ software repository.

    For details on how to write a DUNE DAQ package, please refer to the official
    daq-cmake documentation which defines the DUNE-DAQ C++ repository standard at:
        https://dune-daq-sw.readthedocs.io/en/latest/packages/daq-cmake/

    For details on how to write a Python-only DUNE DAQ package, please refer to the
    official daqpyutils documentation at:
        https://dune-daq-sw.readthedocs.io/en/latest/packages/daqpyutils/
    """
    # Set up the logging instance
    log.setLevel(logging_log_level_to_int(log_level))

    # Perform the common checks on the package name and path
    if package_name == ".":
        log.error(
            "You passed '.' as the name of the package,"
            " which is not a valid package name."
        )
        sys.exit(1)
    package_path = Path.cwd() / package_name
    if package_path.exists() and package_path.is_dir():
        log.error(
            "[red]The directory %s already exists [/red]. Please remove it or choose "
            "a different package name.",
            package_name,
        )
        sys.exit(1)

    # Format the requirements and applications into lists
    requirements: list[str] = list(requirements_tuple)
    applications: list[str] = list(applications_tuple)

    # Unpack the requirements and applications from the files if provided
    applications = unpack_items("applications", applications, applications_file)
    if applications:
        log.info("Applications to be created: %s", applications)
    else:
        log.info("No applications have been specified for creation.")

    requirements = unpack_items("requirements", requirements, requirements_file)
    if requirements:
        log.info("Requirements to be added to pyproject.toml: %s", requirements)
    else:
        log.info("No requirements have been specified for addition to pyproject.toml.")

    # Validate the package name and application names against the naming conventions
    validate_compliance_with_naming_conventions(package_name, applications)

    # Set up the package path
    package_path = Path.cwd() / Path(package_name)
    log.info("Creating package %s in %s", package_name, package_path)

    # Default string for package description if not provided
    needs_description: bool = (
        not package_description or package_description.strip() == ""
    )
    if package_description is None:
        package_description = "# No Official User Documentation Has Been Written Yet."

    make_subdirs(package_path, applications)
    log.debug("Subdirectories created in %s", package_path)
    make_files(package_path, requirements, applications, package_description, strict)
    summary_logging(package_name, needs_description)


if __name__ == "__main__":
    main()
