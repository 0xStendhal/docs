# Contributing to the Raydium documentation

Thank you for considering a contribution. This documentation is community-maintained, and pull requests are welcomed from developers, researchers, integrators, and end users alike. Even small fixes — a typo, a stale program ID, a clearer sentence — are appreciated.

This guide covers how to contribute, the conventions the docs follow, and what reviewers will look at when your PR lands.

## Ways to contribute

You don't need to be a Solana engineer to help. Useful contributions include:

- **Corrections.** Stale SDK calls, outdated program IDs, wrong fee numbers, broken links.
- **Clarifications.** A page that's correct but hard to follow — propose a rewrite.
- **Examples.** A copy-pasteable snippet for a flow that's only described in prose today.
- **New pages.** Filling in a gap that fits the architecture (talk to us first via an issue if it's a big one).
- **Diagrams.** Architecture diagrams, account-flow diagrams, math illustrations. Source files commit alongside the SVG.
- **Translations.** If you'd like to maintain a translation, open an issue first so we can scope navigation and tooling.

If you're unsure whether something fits, open an issue — early signal is cheap.

## Before you write — read these two files

Two files in the repo root define the rules of the road. Skimming them saves rework:

- [`ARCHITECTURE.mdx`](./ARCHITECTURE.mdx) — the audience model, the chapter map, the directory layout, and the per-product page template. New pages and structural changes must fit here.
- [`AGENTS.md`](./AGENTS.md) — terminology, style preferences, and content boundaries. Useful for human contributors, not just AI agents.

Pages that drift from the architecture (e.g., a deep CLMM math discussion lodged inside a user flow) will be moved during review.

## Issue and PR workflow

### Opening an issue

If you spot a problem you're not ready to fix, [open an issue](https://github.com/<org>/<repo>/issues/new). Helpful issues include:

- The page URL or file path.
- A short description of what's wrong or missing.
- (For correctness issues) a source — SDK code, on-chain account snapshot, or a transaction signature on Solscan/SolanaFM.

### Submitting a PR

1. **Fork** the repo and create a feature branch off `main`. Branch names like `fix/clmm-fee-tier-table` or `add/launchlab-creator-fees` are easier to triage than `patch-1`.
2. **Make the change.** Run `mint dev` locally to preview.
3. **Self-check.** Run `mint broken-links`. The repo also expects 0 broken internal links — see "Pre-merge checklist" below.
4. **Open a PR.** Reference any related issue. Describe what changed and why. Include before/after screenshots for layout changes.

PRs are reviewed by maintainers; we aim to respond within a few days. We may push small edits onto your branch (rewording, frontmatter fixes) — let us know if you'd rather review those changes first.

## Writing style

The full style is in `AGENTS.md`. The headline rules:

- **Active voice, second person.** "Run the command" beats "the command should be run." Address the reader as "you."
- **One idea per sentence.** Two short sentences usually beat one long one with a clause inside it.
- **Sentence case for headings.** "Create a CPMM pool" — not "Create a CPMM Pool."
- **Bold for UI elements.** Click **Settings**.
- **Code formatting** for file names, commands, paths, program IDs, and code references.
- **No marketing voice.** No superlatives, no hype. The docs are reference material; trust the facts to do the work.
- **No emoji** (unless the user asks for them in their own contribution).

## Per-product page template

Every product folder follows the same shape so the four product lines stay comparable:

| File | Purpose |
|------|---------|
| `index.mdx` | Chapter landing: one-paragraph intro, when-to-use, links to sub-pages, key program ID. |
| `overview.mdx` | Conceptual model + diagram. |
| `accounts.mdx` | Every on-chain account: PDA seeds, field layout, invariants, IDL reference. |
| `math.mdx` | Pricing formulas and numerical examples. Cross-link to `algorithms/`. |
| `instructions.mdx` | Full instruction reference: args, account list, pre/post conditions, error codes. |
| `fees.mdx` | Fee tiers, fee splits (LP / protocol / fund / creator). For CLMM, also reward emissions. |
| `code-demos.mdx` | Copy-pasteable TypeScript + Rust examples for every flow. |

CLMM adds `ticks-and-positions.mdx`. LaunchLab adds `bonding-curve.mdx`. New product chapters should follow this template unless there's a strong reason not to.

## Code-sample requirements

Stale code samples are the #1 failure mode of DeFi documentation. To keep them honest:

- **Pin the version.** Every code-heavy page declares — near the top — the SDK version (`@raydium-io/raydium-sdk-v2@x.y.z`), the program ID, the Solana cluster (mainnet-beta unless explicitly otherwise), and the last-verified date.
- **Use the canonical SDK.** TypeScript examples use [`raydium-sdk-V2`](https://github.com/raydium-io/raydium-sdk-V2). Rust CPI examples use the published crate (`raydium-cp-swap` etc.). Don't introduce one-off forks unless absolutely necessary.
- **Keep examples self-contained.** A reader should be able to copy the block, fill in their wallet/RPC/mint, and run it. No "see the demo repo" without showing the relevant lines inline.
- **Use realistic addresses.** Reference real mainnet program IDs from `reference/program-addresses.mdx` rather than placeholders, except for inputs the reader provides (wallets, mints).

If your PR adds or modifies code samples, include the verification date in the page header.

## Cross-references

- **Internal links** use absolute paths starting with `/`, e.g. `/products/cpmm/instructions`. Don't link to the `.mdx` extension.
- **Program IDs** live in `reference/program-addresses.mdx`. Other pages link to it; they don't hardcode IDs.
- **Error codes** live in `reference/error-codes.mdx`. Instruction pages link to the specific anchor (e.g. `/reference/error-codes#clmm`).
- **Math definitions** live in `algorithms/`. Per-product `math.mdx` pages give the product-specific *instantiation* and link back.

## Diagrams

Architecture diagrams are SVGs checked into `/images/architecture/`. Commit the source (Mermaid `.mmd` or draw.io `.drawio`) next to the SVG so the next contributor can edit it. Inline Mermaid blocks in MDX are also acceptable for small diagrams.

## Pre-merge checklist

Before requesting review, please confirm:

- [ ] `mint dev` runs without errors locally.
- [ ] `mint broken-links` reports zero broken links.
- [ ] New pages are added to `docs.json` navigation.
- [ ] New pages have valid frontmatter (`title` and `description`).
- [ ] Code samples include the version banner described above.
- [ ] No `TODO`, `FIXME`, `XXX`, `coming soon`, or placeholder text remains.
- [ ] Internal links use absolute `/path` form, not relative paths.
- [ ] If you renamed or moved a page, set up a redirect in `docs.json` so external links keep working.

## What's out of scope

The architecture explicitly excludes a few things; PRs adding them will be declined or relocated:

- Trading strategy or market advice.
- Token-price predictions.
- Detailed tokenomics modeling beyond what is needed to read the code.
- Internal runbooks containing secrets or admin procedures.

## Translations

This repository is multi-language. Each locale lives under its own top-level directory and is wired into `docs.json` under `navigation.languages`.

### Current locales

| Code | Directory | URL prefix | Status |
|------|-----------|-----------|--------|
| `en` | repo root (no prefix) | `/<path>` | Source of truth. All new content lands in English first; the default locale lives at the root rather than under an `en/` directory. |
| `zh` | [`zh/`](./zh/) | `/zh/<path>` | Skeleton in place. Most pages are translation stubs that link to the English version. Translators welcome. |

Want to add another language (`ja`, `ko`, `es`, etc.)? Open an issue first so we can scope navigation and tooling. The mechanics are identical — mirror the directory tree under `<locale>/`, add a `languages` entry to `docs.json`, and start filling in pages. The default locale is the only one without a directory prefix.

### Translation workflow

1. **Pick a page.** Browse `zh/` (or your target locale) for files containing the "Translation pending" stub. Small, self-contained pages (e.g., glossary entries, single user flows) are good first translations.
2. **Open an issue first** if you're claiming a non-trivial page. This avoids two contributors translating the same page in parallel. Title format: `[zh] Translate /<path>`.
3. **Translate from the matching English file** at the repo root. The directory tree under the root and under `zh/` is identical — translating `products/cpmm/instructions.mdx` means rewriting `zh/products/cpmm/instructions.mdx`.
4. **Keep code blocks unchanged.** Variable names, SDK calls, JSON keys, and file paths stay in their original form. Only translate comments inside code if they are explanatory prose.
5. **Translate frontmatter.** Both `title` and `description` should be in the target language. The `locale` field should match the directory (`zh`, `ja`, etc.).
6. **Update internal links.** Cross-references inside a translated page should point to the same locale: `/zh/products/cpmm/math`, not `/products/cpmm/math` (which is the English/default URL). If the target page hasn't been translated yet, that's fine — the stub already redirects readers to the English version.
7. **Match terminology.** A short glossary lives in `AGENTS.md`. For Chinese, prefer "兑换" over "交换" for swap, "流动性提供者" for LP, "联合曲线" for bonding curve. If you introduce a new term, add it to the glossary so future translators stay consistent.
8. **Translate JSX-component bodies, not the components themselves.** Keep `<Card>`, `<CardGroup>`, `<Info>`, `<Tip>` as-is, but translate their inner text and the `title` prop.
9. **Run `mint dev` locally** and verify the language switcher renders the page correctly. Then run `mint broken-links` to confirm cross-references in the translated tree resolve.

### When the English source changes

When a PR updates an English page that has translations, the translations risk going stale. We handle this by:

- Adding a `last-en-revision: <git-sha>` line to translated pages' frontmatter once they are first translated.
- A maintainer (or a CI check) compares the SHA against the latest `en/` change for that page and flags out-of-date translations as `i18n-stale`.
- Translators rebase their translations as time permits. Pages flagged `i18n-stale` show a small banner reminding readers the English version may be newer.

### Adding a new locale

1. Add a directory `<locale>/` mirroring `en/`. The fastest way is to copy the tree and replace each `.mdx` body with the standard "translation pending" stub (see existing `zh/` pages for the template).
2. Add an entry to `docs.json` under `navigation.languages`:
   ```json
   { "language": "<locale>", "tabs": [ ... copy of en tabs with paths prefixed <locale>/ ... ] }
   ```
3. Update group/tab labels for the new locale if you want them translated (otherwise they fall back to English).
4. Translate the landing page (`<locale>/index.mdx`) first — that's the page most readers see when switching locales.
5. Open a PR titled `i18n: bootstrap <locale>` with the bare skeleton. Subsequent PRs fill in pages.

## Code of conduct

Be respectful. Assume good faith. Critique the work, not the contributor. Reviewers are volunteers and you are too — kindness is mutual.

If you witness or experience harassment in this repo, please flag it to the maintainers via a private channel (Discord DM or email if listed).

## Security disclosures

This repository is for documentation only — it does not host the on-chain programs. **Do not file a public issue for protocol vulnerabilities.** Submit those through the [Raydium bug bounty on Immunefi](https://immunefi.com/bug-bounty/raydium/information/) so disclosure is coordinated and rewarded properly.

If you find a *documentation* issue that could mislead users into a security-relevant mistake (a wrong instruction signer, a wrong PDA seed), it's fine to file it as a regular issue, but flag it as `security-doc` so we can prioritize.

## Recognition

Every merged PR adds the contributor to the project's contributor list. We don't currently maintain a separate `AUTHORS` file — the GitHub contributor graph is the source of truth.

Thank you for helping make these docs better.
