# VoteScope — DAO Proposal Execution Auditor

VoteScope connects an approved DAO mandate to the evidence of its execution. Members inspect each required commitment, optional suggestion, source quotation, execution finding, and challenge instead of trusting a contributor’s completion claim.

**Public app:** https://votescope-dao-auditor.wirymink515.chatgpt.site/

The app runs on **GenLayer Studionet, chain 61999**. It is a development deployment and may reset. Current addresses and verified receipts are recorded in [`docs/deployment.json`](docs/deployment.json) and [`docs/verified-transactions.json`](docs/verified-transactions.json). The demo is explicitly synthetic, not a real DAO decision or treasury action.

![VoteScope public dashboard](docs/votescope-dashboard.jpg)

## Product workflow

1. A DAO publishes an approved governance manifest in its public GitHub repository. The registrar supplies an immutable commit-pinned raw URL, source quotations, a complete commitment checklist, and a challenge window.
2. Independent GenLayer validators fetch identical source bytes and assess whether the checklist covers all explicit obligations, correctly distinguishes optional suggestions, and faithfully represents any native ETH payment fields. The contract freezes the source body, SHA-256, approval citation, registrar, and window.
3. The registrar submits document evidence and/or Ethereum mainnet transaction hashes, mapped to commitments. Validators independently derive findings. Required status fields must agree; explanations can differ. Every affirmative document finding must include an exact quotation from a document mapped to that commitment.
4. Deterministic code overrides payment findings using a fixed RPC endpoint’s transaction recipient, exact integer wei value, and successful mined receipt. The overall outcome is derived in code.
5. Any account can challenge the latest revision during its window using a reason and immutable counter-evidence. A registrar can submit a new revision before expiry, including every prior challenge document. Old revisions and challenges remain visible. A challenged current revision cannot finalize. An unchallenged revision can finalize after its deadline.

## Outcomes

| Outcome | Rule |
| --- | --- |
| `WITHIN_MANDATE` | Every required commitment is fulfilled |
| `PARTIAL_EXECUTION` | Required commitments show mixed or partial execution |
| `OUTSIDE_MANDATE` | At least one required commitment has evidence of an explicit deviation |
| `INSUFFICIENT_EVIDENCE` | All required commitments are unknown, or there are no required commitments |

Optional suggestions never reduce an outcome. Absence of evidence alone does not establish misconduct. Results describe the registered mandate; they do not enforce payments or bind a DAO.

## Use the app with Studio’s built-in wallet

No MetaMask, seed phrase, or private key is needed.

1. Open the public app and select **Use / Select Studio account**. Copy your public account address from https://studio.genlayer.com and enter it. This labels requests; entering an address is **not authentication**.
2. Register a proposal or choose an existing proposal and submit execution evidence. The app prepares the exact method and parameter values and provides copy controls.
3. Follow **Open deployed contract in Studio**, select the prepared write method, paste each field, keep **Normal (Full Consensus)**, and send with Studio’s built-in account.
4. Paste the returned transaction hash into the prepared request or **Transaction activity**. The app reads real receipts, displays pending and provisional acceptance, checks decision outcome and execution success, and waits for finality. Undetermined consensus is a failure even if the leader returned and the transaction later finalized. Timeouts preserve the hash for resuming; they do not trigger resubmission.
5. Refresh the dashboard to inspect the on-chain record, findings, source fingerprints, revisions and challenges.

Signing is a deliberate Studio handoff; the website does not have access to Studio’s private wallet state. Live reads and receipt tracking use `genlayer-js` directly. Transactions must target the configured VoteScope contract. Browser-local activity is a convenience, not the source of audit truth.

## Source and evidence formats

The supported proposal source is a public, commit-pinned UTF-8 GitHub JSON manifest:

```json
{
  "schema": "votescope.proposal.v1",
  "approved": true,
  "approval_url": "https://your-dao.example/proposal/123",
  "body": "The working group shall publish a quarterly treasury report."
}
```

**Approval is publisher-attested.** VoteScope does not verify a Snapshot vote, quorum, DAO membership, repository ownership, or authority of the publisher. Members must verify the repository and approval citation. This boundary is displayed in the app; an arbitrary publisher cannot make a proposal objectively approved by setting a JSON flag.

Commitments require exactly `id`, `text`, `kind`, `quote`, `recipient`, `amount_wei`. Use `REQUIRED` or `OPTIONAL`; `quote` must occur verbatim in the frozen body. Leave both payment fields empty for document commitments. If used, the payment fields must encode one native ETH transfer, with `amount_wei` an integer string and `recipient` an Ethereum address.

Execution evidence requires exactly `commitment_id`, `url`, `transaction_hash`. At least one evidence field must be present. Documents must use `https://raw.githubusercontent.com/OWNER/REPO/FULL_40_CHARACTER_COMMIT/PATH`. Mutable branches, arbitrary hosts and private URLs are rejected. Each document is limited to 24,000 characters; 1–6 evidence items and 1–12 commitments are allowed.

See [`docs/demo-proposal.json`](docs/demo-proposal.json), [`docs/demo-commitments.json`](docs/demo-commitments.json), and [`docs/demo-report.md`](docs/demo-report.md) for synthetic examples. **Never represent these fixtures as real governance or independent completion evidence.**

## Contract API

| Method | Access | Purpose |
| --- | --- | --- |
| `register_proposal(id, title, source_url, commitments_json, challenge_seconds)` | Anyone, unique ID | Freeze and validate the mandate |
| `audit_execution(id, evidence_json)` | Registrar | Create a new evidence-backed audit revision |
| `challenge(id, revision, reason, evidence_url)` | Anyone | Append a challenge to the current revision |
| `finalize(id)` | Anyone | Finalize after the window, only without unresolved current challenges |
| `get_proposal(id)` | Read | JSON record, revisions and challenges |
| `list_proposals()` | Read | JSON array of all records |

Challenge windows are 60–604800 seconds. Sixty seconds is for tests; use at least 24 hours for meaningful review. At most 20 revisions and 50 total challenges per proposal are accepted. There is no administrator override, token custody, upgrade method, or deletion method. A disputed audit that expires stays disputed; it cannot be silently cleared or retroactively revised.

## Development and verification

Requirements: Node.js 22+, Python 3.12+. Install Python dependencies in a virtual environment.

```sh
npm ci
npm test
npm run build
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python scripts/test-contracts.py
genvm-lint check contracts/votescope.py
npm run dev
```

The deployed Studio-compatible runner hash is pinned in the contract. The matching direct runner is `genlayer-test==0.29.0`; newer direct runners use a different SDK namespace and are not interchangeable. `scripts/test-contracts.py` obtains the official GenVM v0.3.0-rc7 runner bundle through the linter, verifies its SHA-256, and populates the direct runner’s expected cache location. It then runs the actual contract source, without rewriting contract logic or substituting a storage implementation. The package and artifact versions are pinned for reproducibility.

The suite includes independent-validator agreement/disagreement tests, authorization and rollback, fabricated quotations, mutable/private URLs, all outcomes, exact native ETH fields, reverted/pending payment receipts, challenge constraints and finalization. Direct tests mock external web/LLM data and do not prove live model behavior. Frontend tests include the actual numeric Studio receipt shape and finalized-undetermined regression. CI runs these checks and a production build.

Live evidence, verification limits, and the reviewer walkthrough are in [`docs/VERIFICATION.md`](docs/VERIFICATION.md). Submission copy is in [`docs/SUBMISSION.md`](docs/SUBMISSION.md).

## Security and trust boundaries

- Model instructions treat source text as untrusted data. Output enums, order, citation membership, commitment mapping, limits and exact numeric checks are enforced outside the model. Prompt injection resistance is a mitigation, not a proof of immunity.
- Semantic consensus compares independently reproduced per-commitment statuses. Malformed model output or validator disagreement can produce an undetermined transaction with no state change; never treat this as a successful audit.
- Public documents can lie. Immutability proves what was reviewed, not the truth of every assertion. Self-reports do not automatically establish underlying work.
- Native ETH verification uses a single fixed public Ethereum RPC. It verifies mined successful direct transfers, not economic finality, payer authorization, ERC-20 events, internal Safe transfers, or cross-chain execution. A temporary outage fails the audit instead of guessing.
- No treasury is connected and no funds are held or distributed. This is an audit registry, not a financial settlement system.
- Current list reads return all proposal records. A production indexer/pagination, authenticated DAO source adapters, fee profiles, anti-spam deposits and token-transfer proofs are future work.

## Architecture

```mermaid
flowchart TD
  M["Commit-pinned mandate"] --> C["GenLayer Intelligent Contract"]
  E["Public documents and Ethereum RPC"] --> C
  C --> V["Independent validator findings"]
  V --> R["Revision and challenge registry"]
  R --> D["VoteScope dashboard"]
  D --> S["Studio built-in signing"]
  S --> C
```

## References

- https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle
- https://docs.genlayer.com/developers/intelligent-contracts/features/web-access
- https://docs.genlayer.com/developers/intelligent-contracts/features/transaction-context
- https://docs.genlayer.com/developers/intelligent-contracts/tools/genlayer-studio
- https://docs.genlayer.com/developers/decentralized-applications/genlayer-js

MIT licensed. Contributions should retain explicit trust boundaries and include evidence for changed behavior.
