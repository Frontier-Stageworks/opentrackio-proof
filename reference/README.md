# reference/

Vendored clones of upstream repositories, kept here purely for discovery and
cross-checking against our own proofs. Nothing under `reference/*/` is tracked
in this repo (see `.gitignore`) and nothing in it is ever modified — nothing
here is a dependency of the Lake build or the battery-tester.

To restore a clone after a fresh checkout, re-clone at the pinned commit
listed below.

## opentrackio (futureuniverse / TrackMen `otrk_math`)

```sh
git clone https://bitbucket.org/futureuniverse/opentrackio.git reference/opentrackio
git -C reference/opentrackio checkout cb7900ee47fa2af1b381a18018a9b8faeadfa017
```

- Upstream: https://bitbucket.org/futureuniverse/opentrackio.git
- Pinned commit: `cb7900ee47fa2af1b381a18018a9b8faeadfa017` (branch `master`,
  "Parentheses and minf/maxf fix", 2025-08-26)
- Cloned: 2026-12-22
- License: BSD-style, Copyright SMPTE (`reference/opentrackio/LICENSE.txt`)

Full discovery index: [`../docs/reference-index-otrk-math.md`](../docs/reference-index-otrk-math.md)
