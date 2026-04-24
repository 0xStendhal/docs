# Documentation project instructions

## About this project

- This is the Raydium documentation set, built on [Mintlify](https://mintlify.com).
- Pages are MDX files with YAML frontmatter; navigation lives in `docs.json`.
- The information architecture, audience model, and chapter map are defined in `ARCHITECTURE.mdx` — consult that before authoring any new page.
- Run `mint dev` to preview locally, `mint broken-links` to check links.

## Terminology

- Prefer **CPMM** (constant-product market maker) for the new default pool, not "v5" or "raydium-cp-swap" outside of code references.
- **AMM v4** is the original constant-product + OpenBook pool — always written with the version suffix.
- **CLMM** is the concentrated-liquidity program; positions are NFTs, not LP tokens.
- **Farm v6** is the current farm generation; v3/v5 are wind-down only.
- **LaunchLab** is the bonding-curve launch program; the user-facing brand is "LaunchLab", not "launchpad".
- **Perps** are powered by Orderly Network (white-label backend); refer to "Raydium Perps" for the product surface and "Orderly" for the underlying venue.
- Use **liquidity provider** or **LP** for stakers in pools/farms; **trader** for swap users.

## Style preferences

- Use active voice and second person ("you").
- Keep sentences concise — one idea per sentence.
- Use sentence case for headings.
- Bold for UI elements: Click **Settings**.
- Code formatting for file names, commands, paths, program IDs, and code references.
- Every code block that targets the SDK or a program ID should pin a version (SDK version, program ID, Solana cluster, last-verified date) per the convention in `ARCHITECTURE.mdx`.

## Content boundaries

The following are explicitly out of scope (see `ARCHITECTURE.mdx` § "What is explicitly out of scope"):

- Trading strategy or market advice.
- Token-price predictions.
- Detailed tokenomics modeling beyond what is needed to read the code.
- Internal runbooks containing secrets or admin procedures.
