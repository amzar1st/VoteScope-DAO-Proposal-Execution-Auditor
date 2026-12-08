# Project Explorer application

**Project name:** VoteScope

**One-liner:** Trace DAO proposal commitments to execution evidence with GenLayer consensus and a public challenge trail.

**Suggested primary category:** Governance / DAO tooling (choose the closest available portal option).

**Suggested topics:** Proposal execution; Treasury accountability.

**Logo:** [`public/votescope-logo.png`](../public/votescope-logo.png), 512 × 512 PNG.

**Website:** https://votescope-dao-auditor.wirymink515.chatgpt.site/

**Repository:** https://github.com/amzar1st/VoteScope-DAO-Proposal-Execution-Auditor

**Contract:** https://explorer-studio.genlayer.com/address/0xAe34ddaBFeaF3f00E0f81129c94AecE20Ecc5bf0

**Deployment transaction:** https://explorer-studio.genlayer.com/transactions/0xf5941132058c8c09e741d380b5716c0295a74aea8e079528d9ae755e8b4dc1f6

**Successful audit transaction:** https://explorer-studio.genlayer.com/transactions/0x44becaaeb681416b7ace0304e366e026bdcbea26de7e8c8cd9828134101accd2

**Finalization transaction:** https://explorer-studio.genlayer.com/transactions/0x4aa7f5746f47231f21e9ba64fb2a1f9590b63df1f537924f7eeb4f18ea3c4566

## Description

VoteScope audits whether DAO execution follows a registered proposal. It freezes a commit-pinned governance manifest, distinguishes required obligations from optional suggestions, and maps public execution evidence to each commitment. GenLayer validators independently derive findings; deterministic code validates exact quotations, recipient addresses and native ETH amounts. Members inspect evidence, hashes, revision history and four bounded outcomes, then submit counter-evidence during a challenge window. Challenged revisions cannot finalize. The public dashboard reads the deployed contract, prepares calls for Studio’s built-in wallet, and tracks real receipts through consensus and finality. The MVP uses publisher-attested approval manifests; it does not authenticate DAO votes or execute treasury payouts. The clearly labeled synthetic demo and automated tests document the implementation and its limits.

## Problem and GenLayer’s role

A passed vote approves a mandate; it does not verify subsequent work. Prose obligations require semantic comparison, while transaction amounts and addresses require exact checks. VoteScope combines independent semantic validation with deterministic invariants and a challenge registry. It is an evidence-linked execution record, rather than a generic AI response generator.

## Reviewer walkthrough

1. Open the website and inspect the synthetic demo’s source, approval trust label and source SHA-256.
2. Expand commitment findings and revision history; follow the immutable evidence links.
3. Open Transaction activity and paste a successful hash from `verified-transactions.json` to verify accepted execution and finality.
4. Select a Studio built-in account. Prepare a proposal, audit, challenge or eligible finalization in the app; sign it in Studio and return the hash.
5. Read `VERIFICATION.md` for exactly which paths were exercised live and which were tested with mocks.

This file is submission copy, not a claim that the portal application has been submitted or accepted.
