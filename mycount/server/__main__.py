"""Run the collector or verify the packaged server offline."""

import argparse

from mycount.server.MyCountServer import MyCountServer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check packaged roles without opening a listener.")
    args = parser.parse_args()
    server = MyCountServer()
    if args.check:
        import bmuml

        if not bmuml.STYLESHEET.is_file() or not all(path.is_file() for path in bmuml.SCRIPTS):
            parser.error("Missing BMUml assets")
        from mycount.activity.RefreshCities import RefreshCities
        from mycount.activity.RunIsoForest import RunIsoForest
        from mycount.server.ControlServer import main as control_main
        from mycount.interface.IsoForestModel import IsoForestModel
        from mycount.server.ControlPages import ControlPages

        ControlPages().reference()
        IsoForestModel().fit(())
        if not ControlPages.favicon():
            parser.error("Missing control assets")
        server.load()
    else:
        server.run()
