import os
import shutil
import tempfile

import click

import pywfm
from pywfm.misc import IWFMMiscellaneous

from pywfm.utilities import extract_all_zips, download_zip, get_iwfm_url


@click.group()
def cli():
    pass


@cli.command()
@click.option("--path", default=None, help="location of the IWFM API to use for pywfm.")
@click.option(
    "--version",
    default=1443,
    help="version of the IWFM API to download and install, by build number, "
    "e.g. 1273, 1403, 1443, 1594, or 1747 (any IWFM release on the CNRA "
    "Open Data Platform)",
)
def setup_pywfm(path, version):
    """Puts the IWFM API into the correct location for use with pywfm"""
    dll_path = os.path.dirname(pywfm.LIB)
    dll_names = pywfm.dll_options
    # create the directory if it doesn't exist
    click.echo(f"Creating {dll_path} in active python environment")
    os.makedirs(dll_path, exist_ok=True)

    # if a path is provided to a local copy of the IWFM API, use it
    if path:

        if os.path.isdir(path):
            found = [
                os.path.join(path, name)
                for name in dll_names
                if os.path.exists(os.path.join(path, name))
            ]
            source = found[0] if found else None
        else:
            source = path if os.path.exists(path) else None

        if source is None:
            raise FileNotFoundError(
                f"{' or '.join(dll_names)} was not found in path provided. "
                "Check the path and try again."
            )

    else:

        temp_path = tempfile.mkdtemp(prefix="pywfm-")
        try:
            download_zip(get_iwfm_url(version), temp_path)

            extract_all_zips(temp_path)

            source = None
            for root, dirs, files in os.walk(temp_path):
                for name in dll_names:
                    if name in files:
                        source = os.path.join(root, name)
                        break
                if source:
                    break

            if source is None:
                raise FileNotFoundError(
                    f"{' or '.join(dll_names)} was not found in the IWFM "
                    f"{version} download."
                )

            target = os.path.join(dll_path, os.path.basename(source))
            shutil.copy2(source, target)
        finally:
            shutil.rmtree(temp_path, ignore_errors=True)

    if path:
        target = os.path.join(dll_path, os.path.basename(source))
        shutil.copy2(source, target)

    click.echo(f"Installed {target}")
    active = pywfm._find_lib()
    if active and os.path.normcase(active) != os.path.normcase(target):
        click.echo(
            f"Note: pywfm loads {active} first. Remove it to use {target}."
        )


@cli.command()
def get_api_version():
    """Returns the version information of the IWFM API"""
    misc = IWFMMiscellaneous()
    version = misc.get_version()

    for pkg, v in version.items():
        print(f"{pkg:.<50s} {v}")
