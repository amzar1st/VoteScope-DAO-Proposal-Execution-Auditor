# Architecture and invariants

The Intelligent Contract stores a JSON-encoded record per unique proposal ID in `TreeMap[str, str]`, plus a key list for discovery. JSON boundaries keep records inspectable by SDKs and Studio. State writes occur only after all deterministic and consensus checks succeed. GenVM transaction rollback protects failures.

`register_proposal` freezes commit-pinned source bytes using strict equality and validates exact source quotations. A second independent semantic consensus check verifies full checklist coverage, obligation classification, and source-faithful payment fields. The source’s approval flag is an attestation by its publisher, explicitly not an authenticated vote result.

`audit_execution` captures storage-derived inputs before entering non-deterministic blocks. Validators independently fetch frozen documents / fixed Ethereum RPC inputs through strict equality, then independently derive every commitment status. A custom validator compares the stable status vector, rather than checking only leader JSON shape. Deterministic code validates quotation membership and commitment mapping, overrides native ETH checks, derives the outcome and saves an append-only revision.

Each revision owns its challenge deadline. `challenge` binds counter-evidence and caller to the current revision, and prevents duplicate challenges by the same account on that revision. `finalize` requires deadline expiry and absence of unresolved current-revision challenges. A new revision is possible only before the current deadline and must include all prior challenge documents. No record can be deleted or rewritten by an administrator.

The frontend is a static Vite application. Live reads and receipt monitoring use the pinned GenLayer JavaScript SDK. Writes are prepared as exact method parameters and signed by the user in Studio’s built-in wallet. The website never receives a private key. It retains submitted hashes locally for resuming after a timeout. A receipt must show an accepted decision, successful execution and finalization before success is displayed; finalized-undetermined is a failure.

The app has no backend credential store, no treasury wallet, no payment settlement and no write proxy. A future production adapter should authenticate DAO governance sources, add confirmed token-transfer proofs and index/paginate records without weakening these invariants.
