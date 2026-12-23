# Ambiguity Register — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22.

Pointer to `docs/laps/camera-pose-orientation/ambiguity-register.md`, the
parent register for the whole camera-pose arc.

- **AMB-CP-06** (mounting offset = chain entry): fully resolved and made
  concrete by this slice. See `statement-audit.md` — a mounting offset is
  the last element of the chain, no separate theorem family needed.
- No new ambiguities beyond a verified-not-assumed ordering check
  (`statement-audit.md`'s `List.prod` vs. manuscript comparison) were found
  during this slice's Stop 1/2 planning. If Stop 3 implementation surfaces
  ambiguity pressure, it will be recorded here before continuing.
