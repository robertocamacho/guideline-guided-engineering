"""Repository layout for the PoC-002 results analysis. Outputs go to POC002_OUT (default: this reports folder)."""
import os
from pathlib import Path
REP = Path(__file__).resolve().parents[1]            # research/poc-002/reports
EXP = REP.parent                                      # research/poc-002
DATA, EVID, RECORDS = REP / "data", REP / "evidence", REP / "records"
OUT = Path(os.environ.get("POC002_OUT", REP))
OUT_DATA, OUT_FIG = OUT / "data", OUT / "figures"
HARNESS = EXP / "experimental-setup/acceptance/test_acceptance.py"
