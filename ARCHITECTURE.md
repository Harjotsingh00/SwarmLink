# Architecture

## Phase 1 component boundaries

`DroneAgent` owns its position, battery, status, current task, route, neighbors, local task registry, and bounded task history. Its `handle_message` method makes local updates based on validated inbound messages. An agent does not query a coordinator for state changes.

`InMemoryTransport` is a simulation-only delivery facility. Agents register inboxes and send messages addressed to peers; transport neither interprets task content nor chooses assignments. It supports an optional deterministic delivery delay and per-recipient disconnection for subsequent failure experiments. `AgentRegistry` is a local harness convenience for looking up agent instances and wiring their peer IDs, not a decision service.

`models.py` contains Pydantic v2 models. Messages are immutable, have unique IDs and UTC timestamps, identify sender and recipient, and carry typed JSON-compatible payload data. Tasks and agent snapshots are validated independently.

## Initial consistency and failure assumptions

The Phase 1 demo runs in one process with reliable in-memory queues. Each agent's state is authoritative only for that agent; a received status is a peer observation, not a global truth. Message IDs are deduplicated per agent with a bounded cache. This does not establish consensus, durable delivery, exactly-once processing, or convergence under partitions. Those guarantees are intentionally not claimed. Later auction and recovery phases will use assignment versions, expirations, deterministic tie-breaking, retry rules, and explicit reconciliation, then document their limits.

## Safety boundary

All positions, routes, energy estimates, and failure behavior are simulation concepts. This prototype has no flight-control interface and must not be used to command physical drones or to assert certified collision avoidance or airspace compliance.

## Planned evolution

The roadmap adds distributed task auctions, graph routing and route reservations, battery-aware feasibility, heartbeat-based recovery, reproducible simulation and baseline experiments, then FastAPI/WebSocket and React visualization. Those components must consume simulation events and preserve local agent decisions; presentation and transport layers must not silently become centralized decision-makers.\n