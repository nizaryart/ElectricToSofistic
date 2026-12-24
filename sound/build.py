"""Copies sound/voice.js and sound/pad.js into rack.html, so the rack stays a single file. Run: python3 sound/build.py"""
import os, re
d = os.path.dirname(os.path.abspath(__file__)); p = os.path.join(d, "..", "rack.html")
s = open(p).read(); v = "".join(open(os.path.join(d, f)).read() for f in ("voice.js", "pad.js"))
s, n = re.subn(r'(<script type="text/plain" id="dsp">\n).*?(</script>)', lambda m: m[1] + v + m[2], s, flags=re.S)
assert n == 1; open(p, "w").write(s)
