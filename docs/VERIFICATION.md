# Verification record

Checked 8 December 2026. Sources of truth are live Studionet receipts, contract code returned by RPC, and contract reads. The JSON records in this directory preserve the check timestamp and transaction hashes so reviewers can repeat verification.

## Current deployment

- Network: GenLayer Studionet, chain ID 61999.
- Contract: `0xAe34ddaBFeaF3f00E0f81129c94AecE20Ecc5bf0`.
- Deployment: `0xf5941132058c8c09e741d380b5716c0295a74aea8e079528d9ae755e8b4dc1f6`.
- Local source matches the code returned by `getContractCode` byte for byte; SHA-256 `34ad85dbca68b964a8d04738754050d32775d5a9dedb1eeb63d88b732022d5be`.
- Studio built-in account used for deployment and writes: `0xd410A16A05022918E5F8FBC0f4aCBA41AD86F00C`.
- All live checks use Normal / Full Consensus, not Leader Only.

## Live workflow

The synthetic manifest and reports are pinned to repository commit `62cb2fba244c191e97f6f18c4dffc4bc40dd889e`. These fixtures intentionally represent no real DAO vote, payment or work authorization.

| Step | Transaction | Observed behavior |
| --- | --- | --- |
| Register mandate | `0xfe742676a5a0dc90b273bdbcd42c573a47ceba379dc6fbeab438b90cb5f11843` | Approved manifest frozen, source hash and 3 commitments saved |
| Audit execution | `0x44becaaeb681416b7ace0304e366e026bdcbea26de7e8c8cd9828134101accd2` | Full consensus, successful finalized execution, revision 1 saved |
| Submit challenge | `0xb668c0aeba087bcb83ec620b06987853755f96e39d76483d02449ef6619800ba` | Counter-evidence hash and revision-specific challenge saved |

Audit result: `PARTIAL_EXECUTION`. The report artifact itself establishes the required publication; the missing ledger remains `UNKNOWN`; the community call is `OPTIONAL`. See `onchain-state.json` for exact saved quotations, explanations, evidence URLs and deadlines. The current challenge remains visible and prevents this revision from finalizing.

The website was published publicly and browser-tested for live contract reads, account selection, registration-receipt tracking, navigation and layout. Transaction signing is handed to Studio’s built-in wallet; the website does not claim to control or authenticate Studio accounts. The app verifies both consensus decision and successful execution before showing finalized success.

A separate synthetic record `votescope-finality-01` used a 60-second review window to test finalization without changing the challenged demonstration. Registration `0x384c26347a616c850e7229a57ba7fbf6acf83ff821226a710c2824a99f352154`, audit `0xc26bc7e44236c8cd17b29bce0ce8a340a515d7b45e2c5ced5734412966549b59`, and finalization `0x4aa7f5746f47231f21e9ba64fb2a1f9590b63df1f537924f7eeb4f18ea3c4566` all reached accepted, successful finalized execution. The contract read shows `finalized: true`; the frontend disables further writes on this record. The 60-second window is a test fixture, not a recommended DAO review period.

Screenshots from the actual public deployment are [`votescope-dashboard.jpg`](votescope-dashboard.jpg) and [`votescope-findings.jpg`](votescope-findings.jpg). The website was also checked for exact method/parameter preparation and the Studio signing handoff. A prepared registration was left unsigned to avoid an unnecessary duplicate on-chain record.

## Automated verification

- 26 contract tests pass using the actual pinned Studio-compatible source and official direct runner, with mocked external evidence / model outputs.
- 11 frontend lifecycle and safety tests pass.
- GenVM linter: all 3 safety checks pass; SDK validation passes (6 methods: 2 views, 4 writes).
- Production Vite build passes. The GenLayer SDK vendor chunk is about 675 kB uncompressed (148 kB gzip); Vite emits a size advisory, not a build failure.
- The direct suite tests independent-validator agreement and forged-status rejection, four aggregate outcomes, registrar authorization, source restrictions, fabricated quotations, numeric ETH checks, missing/reverted receipts, challenge deadlines, stale and duplicate challenges, rollback and finalization.
- Failure, timeout and undetermined paths are automated tests; no intentional invalid live transaction is required.

Direct mocks do not establish real model accuracy, independent document truth, RPC trust, mainnet readiness or every production edge case. Live Ethereum payments were not made for testing. Native ETH checks are exercised with controlled RPC fixtures; there is no verified live payment claim.

## Fixed live-discovered failures

The initial contract at `0x0D1FB3B4AC110B1267733fBAF27c58B014d79584` is superseded. Its demo registration succeeded, but audit transaction `0x37e8d2d4b93b52339f0850110222113c356dc77347f49e8520e159adf7c77ef2` finalized with an **undetermined consensus decision**. Some validators returned textual output that failed JSON parsing. No audit revision was saved. This is not evidence of a successful audit.

The corrected contract explicitly requests structured JSON, keeps independent status comparisons, and clarifies how unpublished work differs from a conflicting action. The frontend now handles numeric Studio receipt statuses and checks decision outcome as well as execution return. A finalized transaction alone is insufficient. Regression tests cover this exact condition. The source change required a new deployment; the old instance was not upgraded or silently reused.

## Reproduce the evidence

```sh
node scripts/verify-deployment.mjs
node scripts/collect-evidence.mjs
```

These are read-only RPC checks. `deployment.json`, `verified-transactions.json`, `transaction-hashes.json` and `onchain-state.json` are the machine-readable handoff. Full raw receipts can be queried from the listed hashes; irrelevant validator configuration and repetitive logs are not published as project source.

## Hosted CI

GitHub Actions **VoteScope checks**, run 1 (`48082226965`), completed successfully for implementation commit `cf1b5edca3261289d4e84a2bf8a82d43ba7f6dab`. This independently ran dependency installation, frontend tests, the production build, contract tests and GenVM validation. Evidence-only updates do not rerun unchanged code checks.

## Explicit limitations

Approval is publisher-attested, documents can contain false claims, and a single fixed Ethereum RPC is a trust dependency. The current payment adapter supports direct native ETH transfers only, without payer authority or token/internal-transfer proofs. Challenge spam can delay finalization; no adjudicator can clear a challenged expired record. Studionet can reset. This is an evidence audit registry, not treasury settlement or an authenticated vote oracle.
