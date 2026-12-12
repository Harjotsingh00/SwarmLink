# SwarmLink

SwarmLink is a software-only research prototype for decentralized coordination in simulated drone logistics. It does not control physical aircraft or provide certified aviation safety functions.

## Current milestone

Phase 1 establishes validated domain models, independent drone-agent state, a lightweight asynchronous in-memory peer message transport, and a five-agent demonstration. The transport only delivers messages; agents retain their own decision-making state. Auction allocation, navigation, fault recovery, API, and frontend are later milestones.

## Quick start

Requires Python 3.12 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m swarmlink
python -m pytest
```

The demonstration initializes five agents, sends a validated status message between two peers, and prints their independent states. Run it from the repository root.

## Repository layout

- `swarmlink/models.py`: validated message, agent state, and delivery task models.
- `swarmlink/agent.py`: local state and per-agent message handling.
- `swarmlink/communication.py`: asynchronous in-memory transport and agent registry.
- `swarmlink/demo.py`: deterministic five-agent Phase 1 demonstration.
- `tests/`: model and asynchronous communication tests.
- `ARCHITECTURE.md`: component boundaries and consistency assumptions.
- `ROADMAP.md`: phased delivery plan and current TODOs.

## Development

Run `python -m pytest` for the current test suite. Install the package in editable mode with `python -m pip install -e ".[dev]"` if desired. No frontend or physical drone integration is included.\n