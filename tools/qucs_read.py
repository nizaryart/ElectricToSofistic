"""Reads a Qucs-S dataset (.dat.ngspice): read(path) -> {name: (indep_name, array)}. Complex values stay complex."""
import re, sys, numpy as np
def read(p):
    out = {}
    for k, h, body in re.findall(r"<(indep|dep) ([^>]*)>\n(.*?)</", open(p, errors="replace").read(), re.S):
        n = h.split(); v = np.array([complex(x.replace("+j", "+").replace("-j", "-")+"j" if "j" in x else x) for x in body.split()]); out[n[0]] = (None if k == "indep" else n[1], v if np.iscomplexobj(v) and abs(v.imag).max() > 0 else v.real)
    return out
if __name__ == "__main__":
    for k, (i, v) in read(sys.argv[1]).items(): print(k, i, len(v))
