# SUMMAMENS Core

**Experimental cognitive architecture · research prototype 0.1**

SUMMAMENS Core is a local, model-independent research prototype exploring how persistent memory, traceable evidence and bounded collective decision-making could be combined in future machine intelligence.

It complements the longitudinal research and eleven research syntheses at [SUMMAMENS](https://summamens.com/). This repository is a technical experiment, not a trained foundation model, an autonomous AI or a claim of machine consciousness.

## Try the interactive demonstrator

**[Launch SUMMAMENS Core on Hugging Face](https://huggingface.co/spaces/summamens/summamens-core)** — explore the same baseline scenario in a browser, adjust source labels, confidence and agent proposals, and inspect why a decision is eligible for human review or requires further review. No model or inference API is used. The browser port reconstructs memory for each run; the Python reference demonstrates persistence across reloads.



## Architecture

```mermaid
flowchart LR
    E[Evidence] --> M[Hash-linked memory]
    M --> R[Deterministic retrieval]
    R --> P[Agent proposals]
    P --> G[Bounded review gate]
    G --> H[Human review]
```

- **Memory:** an append-only event chain with integrity verification on reload.
- **Retrieval:** deterministic token-overlap retrieval with stable ordering.
- **Evidence:** source labels, explicit confidence inputs and traceable identifiers.
- **Decision gate:** checks agreement, distinct agent and source labels, evidence existence, confidence and an action allowlist. It never executes actions.
- **Evaluation:** unit tests and a synthetic scenario with disagreement and agreement.

## Run locally

Requires Python 3.10+ and no third-party packages, model downloads, credentials or paid services.

```sh
python summamens_core.py --demo
python -m unittest -v
```

The example output is generated from synthetic inputs. It demonstrates software behavior, not empirical intelligence or agent performance.

## Research questions

1. **Persistent minds:** how can memory remain inspectable across sessions and revisions?
2. **Emergent civilizations:** how can collective decisions retain provenance and make disagreement visible?
3. **Autonomous minds:** how can permissions constrain proposed actions independently of agent agreement?
4. **Self-transforming minds:** how could proposed policy changes be evaluated before adoption?

## Limitations and next steps

The current prototype is a deterministic rules-based reference implementation. Agent identities, source labels and confidence are unverified inputs; a distinct label does not establish genuine independence. The hash chain detects accidental or partial modifications but is not a cryptographic signature or an externally anchored record. The retrieval algorithm is lexical, not semantic. The gate does not establish truth or safety and is not suitable as a production authorization system.

Potential next experiments include model adapters, counter-evidence tracking, calibrated uncertainty, persistence under failure, and controlled multi-agent simulation. Any results should include reproducible configurations, baselines, limitations and synthetic/empirical distinctions.

## Contact

[Research and analysis](https://summamens.com/) · [Signals](https://summamens.com/signals) · [Perspectives](https://summamens.com/perspectives) · info@summamens.com

© 2026 SUMMAMENS. License not yet specified; no open-source license is implied.
