# SLOOP Sound Lab corresponding source

The application is licensed GPL-3.0-only. See [COPYING](COPYING). The [page source](../index.html) is unminified. The audio module is built from the [SLOOP 2.8.5 source, pinned to bac9c05](https://github.com/isod89/sloop-fm1/tree/bac9c05ea7627449405aa10e48da21d75b6c8c56) and this directory's audition adapter. [Download that complete SLOOP source snapshot](https://codeload.github.com/isod89/sloop-fm1/tar.gz/bac9c05ea7627449405aa10e48da21d75b6c8c56), including [sample attribution and CC0 material](https://github.com/isod89/sloop-fm1/tree/bac9c05ea7627449405aa10e48da21d75b6c8c56/assets/samples-cc0).

To rebuild: install clang, wasm-ld and Python 3, extract SLOOP's snapshot, and run `bash build.sh /absolute/path/to/extracted-sloop` in this directory. Place the resulting audition.wasm beside index.html and serve that directory over HTTP(S). No FM-1, JieLi SDK or phone permissions are required. Sound Lab does not modify firmware.

Ratings are stored in localStorage on the current browser. Copy/paste or file import/export merges by sound ID, replacing scores for matching sounds. No ratings are sent to GitHub or to any server.
