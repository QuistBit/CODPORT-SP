from pathlib import Path
import sys
w=Path(sys.argv[1])
t=(w/'receive.py').read_bytes().replace(b"'stock','selected','checked'",b"'tagged','tagsafe'")
assert t.count(b"'tagged','tagsafe'")==1
with (w/'tags.py').open("xb")as f:f.write(t)
