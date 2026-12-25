import click


@click.group()
def cli():
    pass


@cli.command(
    hidden=True,
    context_settings={"ignore_unknown_options": True, "allow_extra_args": True},
)
def setup_pywfm():
    """Removed in pywfm 1.0; prints what to use instead."""
    raise click.ClickException(
        "setup-pywfm was removed in pywfm 1.0: every install now includes an "
        "IWFM library. The pip wheels bundle one, and a conda install gets the "
        "iwfmdll package (choose its version with conda, e.g. "
        "conda install -c cadwr-sgmo iwfmdll=2025.0.1747). To use another "
        "library, set PYWFM_DLL to its path or call pywfm.load_dll(path)."
    )


@cli.command()
def get_api_version():
    """Returns the version information of the IWFM API"""
    from pywfm import dll_path, abi
    from pywfm.misc import IWFMMiscellaneous

    misc = IWFMMiscellaneous()
    version = misc.get_version()

    for pkg, v in version.items():
        print(f"{pkg:.<50s} {v}")
    print(f"{'Library':.<50s} {dll_path()}")
    print(f"{'API generation':.<50s} {abi()}")
