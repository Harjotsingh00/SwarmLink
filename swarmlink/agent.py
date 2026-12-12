"""Autonomous agent with locally owned state and message handling."""

from collections import deque
from typing import Deque

from swarmlink.models import AgentState, AgentStatus, DeliveryTask, Message, MessageType


class DroneAgent:
    """One simulated drone decision-maker; no shared mutable state with peers."""

    def __init__(self, drone_id: str, *, battery_percentage: float = 100.0) -> None:
        self.state = AgentState(drone_id=drone_id, battery_percentage=battery_percentage)
        self._seen_message_ids: set[str] = set()
        self._seen_order: Deque[str] = deque()
        self._dedupe_limit = 2048
        self.task_history: list[str] = []

    @property
    def drone_id(self) -> str:
        return self.state.drone_id

    def set_neighbors(self, neighbor_ids: set[str]) -> None:
        if self.drone_id in neighbor_ids:
            raise ValueError("An agent cannot be its own neighbor")
        self.state.neighboring_agents = set(neighbor_ids)

    def create_message(
        self, receiver_id: str, message_type: MessageType, payload: dict | None = None
    ) -> Message:
        if receiver_id not in self.state.neighboring_agents:
            raise ValueError(f"{receiver_id!r} is not a known neighbor of {self.drone_id!r}")
        return Message(
            sender_id=self.drone_id,
            receiver_id=receiver_id,
            message_type=message_type,
            payload=payload or {},
        )

    def handle_message(self, message: Message) -> bool:
        """Apply one peer observation locally; return False for a duplicate."""
        if message.receiver_id != self.drone_id:
            raise ValueError("Message recipient does not match this agent")
        if message.message_id in self._seen_message_ids:
            return False
        self._remember_message(message.message_id)

        if message.message_type == MessageType.AGENT_STATUS:
            peer_id = message.sender_id
            if peer_id in self.state.neighboring_agents:
                # This is a local observation and never mutates the peer's state.
                self.state.peer_observations[peer_id] = dict(message.payload)
        elif message.message_type in (MessageType.TASK_ANNOUNCEMENT, MessageType.TASK_RELEASED):
            task_data = message.payload.get("task")
            if task_data:
                task = DeliveryTask.model_validate(task_data)
                self.state.local_task_registry[task.task_id] = task
        elif message.message_type == MessageType.TASK_COMPLETED:
            task_id = message.payload.get("task_id")
            if isinstance(task_id, str):
                self.state.local_task_registry.pop(task_id, None)
        elif message.message_type == MessageType.AGENT_FAILURE:
            if message.sender_id in self.state.neighboring_agents:
                # Failure is a local observation; it doesn't mutate the peer's state.
                self.state.neighboring_agents.discard(message.sender_id)
        return True

    def assign_task(self, task: DeliveryTask) -> None:
        if self.state.operational_status in (AgentStatus.FAILED, AgentStatus.OFFLINE):
            raise ValueError("Unavailable agent cannot accept a task")
        self.state.assigned_task = task
        self.state.destination = task.destination
        self.state.operational_status = AgentStatus.ASSIGNED
        self.state.local_task_registry[task.task_id] = task

    def complete_task(self) -> None:
        task = self.state.assigned_task
        if task is None:
            raise ValueError("No task is assigned")
        self.task_history.append(task.task_id)
        self.state.local_task_registry.pop(task.task_id, None)
        self.state.assigned_task = None
        self.state.destination = None
        self.state.operational_status = AgentStatus.AVAILABLE

    def _remember_message(self, message_id: str) -> None:
        self._seen_message_ids.add(message_id)
        self._seen_order.append(message_id)
        if len(self._seen_order) > self._dedupe_limit:
            expired_id = self._seen_order.popleft()
            self._seen_message_ids.discard(expired_id)\n