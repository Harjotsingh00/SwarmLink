"""Validated domain models for SwarmLink's simulation layer."""

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class AgentStatus(StrEnum):
    IDLE = "IDLE"
    AVAILABLE = "AVAILABLE"
    NEGOTIATING = "NEGOTIATING"
    ASSIGNED = "ASSIGNED"
    DELIVERING = "DELIVERING"
    RETURNING = "RETURNING"
    LOW_BATTERY = "LOW_BATTERY"
    FAILED = "FAILED"
    OFFLINE = "OFFLINE"


class MessageType(StrEnum):
    TASK_ANNOUNCEMENT = "TASK_ANNOUNCEMENT"
    TASK_BID = "TASK_BID"
    BID_ACCEPTED = "BID_ACCEPTED"
    BID_REJECTED = "BID_REJECTED"
    AGENT_STATUS = "AGENT_STATUS"
    ROUTE_INTENT = "ROUTE_INTENT"
    TASK_COMPLETED = "TASK_COMPLETED"
    AGENT_FAILURE = "AGENT_FAILURE"
    TASK_RELEASED = "TASK_RELEASED"
    HEARTBEAT = "HEARTBEAT"


class DeliveryTask(BaseModel):
    """A delivery request represented in simulation coordinates."""

    model_config = ConfigDict(frozen=True)

    task_id: str = Field(min_length=1)
    pickup: tuple[float, float]
    destination: tuple[float, float]
    priority: int = Field(default=1, ge=1, le=5)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AgentState(BaseModel):
    """A validated snapshot of one agent's locally owned operational state."""

    model_config = ConfigDict(validate_assignment=True)

    drone_id: str = Field(min_length=1)
    current_position: tuple[float, float] = (0.0, 0.0)
    destination: tuple[float, float] | None = None
    battery_percentage: float = Field(default=100.0, ge=0.0, le=100.0)
    operational_status: AgentStatus = AgentStatus.IDLE
    assigned_task: DeliveryTask | None = None
    current_route: list[tuple[float, float]] = Field(default_factory=list)
    neighboring_agents: set[str] = Field(default_factory=set)
    peer_observations: dict[str, dict[str, Any]] = Field(default_factory=dict)
    local_task_registry: dict[str, DeliveryTask] = Field(default_factory=dict)
    communication_status: bool = True


class Message(BaseModel):
    """Immutable, validated peer-to-peer message envelope."""

    model_config = ConfigDict(frozen=True)

    sender_id: str = Field(min_length=1)
    receiver_id: str = Field(min_length=1)
    message_id: str = Field(default_factory=lambda: str(uuid4()), min_length=1)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    message_type: MessageType
    payload: dict[str, Any] = Field(default_factory=dict)\n