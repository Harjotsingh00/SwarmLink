"""Simulation-only asynchronous message delivery and local agent registry."""

import asyncio
from collections.abc import Callable

from swarmlink.agent import DroneAgent
from swarmlink.models import Message


class InMemoryTransport:
    """Routes envelopes to peer inboxes without interpreting or deciding them."""

    def __init__(self, *, delivery_delay: Callable[[Message], float] | None = None) -> None:
        self._inboxes: dict[str, asyncio.Queue[Message]] = {}
        self._delay = delivery_delay or (lambda _message: 0.0)
        self._disconnected: set[str] = set()

    def register(self, agent_id: str) -> asyncio.Queue[Message]:
        if agent_id in self._inboxes:
            raise ValueError(f"Agent {agent_id!r} is already registered")
        inbox: asyncio.Queue[Message] = asyncio.Queue()
        self._inboxes[agent_id] = inbox
        return inbox

    async def send(self, message: Message) -> bool:
        inbox = self._inboxes.get(message.receiver_id)
        if inbox is None or message.receiver_id in self._disconnected:
            return False
        delay = self._delay(message)
        if delay < 0:
            raise ValueError("Delivery delay cannot be negative")
        if delay:
            await asyncio.sleep(delay)
        await inbox.put(message)
        return True

    def disconnect(self, agent_id: str) -> None:
        self._disconnected.add(agent_id)

    def reconnect(self, agent_id: str) -> None:
        self._disconnected.discard(agent_id)


class AgentRegistry:
    """Convenience harness for agents and transport inbox consumption."""

    def __init__(self, transport: InMemoryTransport | None = None) -> None:
        self.transport = transport or InMemoryTransport()
        self.agents: dict[str, DroneAgent] = {}
        self.inboxes: dict[str, asyncio.Queue[Message]] = {}

    def add(self, agent: DroneAgent) -> None:
        if agent.drone_id in self.agents:
            raise ValueError(f"Agent {agent.drone_id!r} is already registered")
        self.agents[agent.drone_id] = agent
        self.inboxes[agent.drone_id] = self.transport.register(agent.drone_id)
        agent.set_neighbors(set(self.agents) - {agent.drone_id})
        for existing in self.agents.values():
            if existing.drone_id != agent.drone_id:
                existing.set_neighbors(existing.state.neighboring_agents | {agent.drone_id})

    async def send(self, message: Message) -> bool:
        return await self.transport.send(message)

    async def deliver_one(self, agent_id: str) -> bool:
        try:
            message = self.inboxes[agent_id].get_nowait()
        except asyncio.QueueEmpty:
            return False
        self.agents[agent_id].handle_message(message)
        self.inboxes[agent_id].task_done()
        return True\n