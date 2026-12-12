import asyncio

import pytest
from pydantic import ValidationError

from swarmlink.agent import DroneAgent
from swarmlink.communication import AgentRegistry
from swarmlink.models import AgentStatus, DeliveryTask, Message, MessageType


def make_registry(count: int = 5) -> AgentRegistry:
    registry = AgentRegistry()
    for index in range(count):
        registry.add(DroneAgent(f"drone-{index + 1}", battery_percentage=100 - index))
    return registry


def test_five_agents_have_independent_state() -> None:
    registry = make_registry()
    assert len(registry.agents) == 5
    first, second = registry.agents["drone-1"], registry.agents["drone-2"]
    first.state.battery_percentage = 42
    first.state.current_route.append((1.0, 2.0))
    assert second.state.battery_percentage == 99
    assert second.state.current_route == []
    assert first.state.current_route is not second.state.current_route


def test_models_validate_input() -> None:
    with pytest.raises(ValidationError):
        DeliveryTask(task_id="bad", pickup=(0, 0), destination=(1, 1), priority=9)
    with pytest.raises(ValidationError):
        Message(sender_id="a", receiver_id="b", message_type="NOT_A_MESSAGE")


def test_peer_message_is_delivered_and_processed_once() -> None:
    async def scenario() -> None:
        registry = make_registry(2)
        sender, receiver = registry.agents.values()
        task = DeliveryTask(task_id="pkg-1", pickup=(1, 2), destination=(4, 5))
        message = sender.create_message(
            receiver.drone_id,
            MessageType.TASK_ANNOUNCEMENT,
            {"task": task.model_dump(mode="json")},
        )
        assert await registry.send(message)
        assert await registry.send(message)
        assert await registry.deliver_one(receiver.drone_id)
        assert await registry.deliver_one(receiver.drone_id)
        assert not await registry.deliver_one(receiver.drone_id)
        assert receiver.state.local_task_registry[task.task_id] == task

    asyncio.run(scenario())


def test_status_message_updates_only_receiver_observation() -> None:
    async def scenario() -> None:
        registry = make_registry(2)
        sender, receiver = registry.agents.values()
        sender.state.operational_status = AgentStatus.AVAILABLE
        message = sender.create_message(
            receiver.drone_id,
            MessageType.AGENT_STATUS,
            {"operational_status": "AVAILABLE", "position": [1, 2]},
        )
        await registry.send(message)
        await registry.deliver_one(receiver.drone_id)
        assert receiver.state.peer_observations[sender.drone_id]["operational_status"] == "AVAILABLE"
        assert sender.state.peer_observations == {}
        assert receiver.state.operational_status == AgentStatus.IDLE

    asyncio.run(scenario())


def test_transport_disconnection_rejects_delivery() -> None:
    async def scenario() -> None:
        registry = make_registry(2)
        sender, receiver = registry.agents.values()
        message = sender.create_message(receiver.drone_id, MessageType.HEARTBEAT)
        registry.transport.disconnect(receiver.drone_id)
        assert not await registry.send(message)
        registry.transport.reconnect(receiver.drone_id)
        assert await registry.send(message)

    asyncio.run(scenario())


def test_agent_rejects_non_neighbor_and_unavailable_assignment() -> None:
    agent = DroneAgent("drone-1")
    with pytest.raises(ValueError):
        agent.create_message("unknown", MessageType.HEARTBEAT)
    agent.state.operational_status = AgentStatus.FAILED
    with pytest.raises(ValueError):
        agent.assign_task(DeliveryTask(task_id="pkg", pickup=(0, 0), destination=(1, 1)))\n