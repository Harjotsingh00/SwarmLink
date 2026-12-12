# Development roadmap

## Current status

- [x] Phase 0: inspect repository; establish package layout, architecture, roadmap, dependencies, and conventions.
- [x] Phase 1 foundation: validated agent/task/message models, independent agents, asynchronous peer transport, five-agent demo, tests.
- [x] Phase 1 acceptance: five independent agents; validated message exchange; independent state updates; tests pass.

## Phases

1. **Core agent framework (in progress):** strengthen lifecycle/state invariants and establish tests.
2. **Decentralized communication:** discovery, message deduplication, timeout/retry behavior, delay, loss, and partition simulation.
3. **Distributed allocation:** local suitability bids, versioned task auctions, expiry, deterministic conflict resolution, and completion propagation.
4. **Navigation:** weighted graph routes, battery-aware feasibility, restricted edges, and route conflict reservations.
5. **Fault tolerance:** heartbeat suspicion, task release/re-auction, partitions, recovery synchronization, documented consistency limits.
6. **Simulation and evaluation:** seeded configurable scenarios, 5/10/20/50-agent experiments, shared-condition centralized baseline, measured metrics.
7. **Backend API:** FastAPI controls, state endpoints, failure controls, and WebSocket event stream.
8. **Frontend:** React/TypeScript live control center backed by simulation data.
9. **Comparative evaluation:** saved experiment configuration/results, tables, graphs, and recovery/scalability reports.
10. **Final verification and documentation:** unit, integration, API, and UI validation plus complete operating and limitation docs.

## TODO

- [x] Establish Phase 1 agent state, task assignment/completion primitives, message validation/deduplication, and tested peer exchange.
- [ ] Add reliable retry/timeout and simulated packet loss in Phase 2.
- [ ] Add versioned decentralized task auction in Phase 3.
- [ ] Add graph navigation, battery model, and route reservations in Phase 4.
- [ ] Implement and measure fault recovery before describing it as supported.
- [ ] Do not publish performance claims until reproducible baseline experiments exist.

## Conventions

- Python 3.12+, type hints, Pydantic v2 input validation, asyncio for peer messaging.
- Keep transport free of allocation decisions; keep agent decisions local.
- Use deterministic identifiers/ordering where useful and explicit seeds in simulation.
- Tests use pytest and pytest-asyncio; run `python -m pytest` from repository root.
- Do not implement physical flight control or imply aviation certification.\n