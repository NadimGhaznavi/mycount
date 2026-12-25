"""Run the collector or verify the packaged server offline."""

import argparse

from mycount.server.MyCountServer import MyCountServer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check collector setup without opening a listener.")
    args = parser.parse_args()
    server = MyCountServer()
    if args.check:
        import bmuml

        if not bmuml.STYLESHEET.is_file() or not all(path.is_file() for path in bmuml.SCRIPTS):
            parser.error("Missing BMUml assets")
        server.load()
    else:
        server.run()
