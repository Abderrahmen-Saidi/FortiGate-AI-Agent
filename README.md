# FortiGate AI Agent

**Manage and audit a FortiGate firewall in plain English or French, with an LLM that is never allowed to touch the configuration.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FortiOS](https://img.shields.io/badge/FortiOS-REST%20API%20v2-EE3124)
![LLM](https://img.shields.io/badge/NLU-Mistral-F24E1E)
![UI](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Built solo as my final-year (PFE) project during an internship at Kleos Tunisie. It is a lab-validated prototype, not a production product.

<!-- Add a demo GIF or screenshot here: docs/images/demo.gif -->

## The idea

Letting an LLM call a firewall API directly is risky: one hallucinated IP or policy ID can cause an outage. This project draws a hard **trust boundary** instead:

- The **LLM only translates** a sentence into a structured intent (JSON schema).
- **Python does everything else**: grounding against live firewall state, validation, compliance checks, confirmation, snapshot, execution and verification.
- The LLM never builds API requests, never sees API tokens, and never judges whether its own action succeeded.

```mermaid
flowchart LR
    U[User request] --> R{Router}
    R -->|read / knowledge| Q[Live read or RAG answer]
    R -->|write| N[NLU: Mistral to JSON intent]
    N -. trust boundary .-> G[Grounding vs live state]
    G --> V[Validation + compliance]
    V --> C[Human confirmation with diff]
    C --> S[Pre-write snapshot]
    S --> E[Execute via FortiOS REST API]
    E --> F[Verify against live state]
    F --> A[(SHA-256 chained audit log)]
```

## What it does

| Capability | How it works |
|---|---|
| Natural-language control | Policies, routes, addresses, services, users and interface settings, in English or French (38 agent tools) |
| Grounding | Resolves names such as "my web server" to real FortiGate objects; rejects IPs or IDs that do not exist |
| Safety guards | Deterministic validation for risky writes (interface status, routes, services, users, reboot) |
| Compliance engine | Rule catalogue with IDs and severities, e.g. `POL-001` any-to-any accept, `POL-002` Telnet in accept policy, `INTF-001` cleartext management, `ROUTE-001` multiple default routes |
| Human-in-the-loop | Every write shows a diff and waits for `yes` |
| Snapshot and rollback | Pre-change state is captured; `rollback` restores it |
| Verification | After an HTTP 200, the agent re-reads the firewall and compares against the intent |
| Audit trail | Each entry stores the hash of the previous one (SHA-256), so edits to the log are detectable |
| RAG assistant | Answers FortiOS questions from documentation you supply, using Ollama embeddings and ChromaDB |

## Example session

```text
You   > Move policy 4 before policy 3.
Agent > CONFIRMATION REQUIRED
        REORDER: move policy 4 before policy 3   (yes / no)
You   > yes
Agent > Policy 4 moved before policy 3. Verified order:
          ID 1 | LAN-Internet | accept | port2 -> port1
          ID 4 | test1        | accept | port1 -> port2
          ID 3 | BlockSSH     | accept | port1 -> port2
```

## Project layout

```
agent/      router, NLU interpreter, grounder, validator, compliance, snapshot, verifier, executor
modules/    thin FortiOS REST wrappers (policies, routes, addresses, interfaces, users, VPN, ...)
api/        HTTP client
audit/      hash-chained audit logger and report
rag/        document loader, vector store, retriever
ui/         Streamlit components
streamlit_app.py   web interface
agent/agent.py     command-line interface
```

## Getting started

Requirements: Python 3.10+, a FortiGate (a FortiGate-VM works) with a REST API token, a [Mistral API key](https://console.mistral.ai/), and [Ollama](https://ollama.com/) for embeddings.

```bash
git clone https://github.com/Abderrahmen-Saidi/FortiGate-AI-Agent.git
cd FortiGate-AI-Agent
pip install -r requirements.txt
ollama pull nomic-embed-text

cp config.example.py config.py        # or export FORTIGATE_IP, API_TOKEN, MISTRAL_API_KEY
streamlit run streamlit_app.py        # web UI
python agent/agent.py                 # CLI
```

**RAG documents:** FortiOS PDFs are not included (licensing). Put your own in `rag/docs/`, then build the index with `python -m rag.vectorstore`.

Never commit `config.py`, tokens or `logs/`. They are in `.gitignore`.

## Limitations (honest list)

- Rollback does not yet cover resource creation (deleting a newly created object is manual).
- Tested manually against a FortiGate-VM lab; there is no automated test suite yet.
- A FortiGate-VM trial limits the number of policies, which can block creation commands.
- Not hardened for multi-user production use (no RBAC, single session state).

## Roadmap

- [ ] Automated tests for compliance rules, validators and audit-chain verification
- [ ] Rollback for create operations
- [ ] Retry with backoff for the REST client
- [ ] Role-based access control mapped to FortiOS admin profiles
- [ ] Forward audit logs to a SIEM

## License

MIT. See [LICENSE](LICENSE).

Author: [Abderrahmen Saidi](https://github.com/Abderrahmen-Saidi)
