"""Exercise each packaged role offline without changing the native collector."""
from mycount.activity.RefreshCities import RefreshCities
from mycount.activity.RunIsoForest import RunIsoForest
from mycount.interface.IsoForestModel import IsoForestModel
from mycount.server.ControlPages import ControlPages
from mycount.server.ControlServer import main as control_main
from mycount.server.MyCountServer import MyCountServer

import bmuml


if __name__ == "__main__":
    if not bmuml.STYLESHEET.is_file() or not all(path.is_file() for path in bmuml.SCRIPTS):
        raise RuntimeError("Missing BMUml assets")
    MyCountServer().load()
    ControlPages().reference()
    if not ControlPages.favicon():
        raise RuntimeError("Missing control assets")
    IsoForestModel().fit(())
