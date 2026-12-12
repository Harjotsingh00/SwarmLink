"""Five-agent Phase 1 demonstration."""

import asyncio

from swarmlink.agent import DroneAgent
from swarmlink.communication import AgentRegistry
from swarmlink.models import AgentStatus, MessageType


async def run_demo() -> None:
    registry = AgentRegistry()
    for index in range(5):
        registry.add(DroneAgent(f"drone-{index + 1}", battery_percentage=100 - index * 7))

    sender = registry.agents["drone-1"]
    receiver = registry.agents["drone-2"]
    sender.state.operational_status = AgentStatus.AVAILABLE
    message = sender.create_message(
        receiver.drone_id,
        MessageType.AGENT_STATUS,
        {"operational_status": sender.state.operational_status.value,
         "position": list(sender.state.current_position)},
    )
    await registry.send(message)
    await registry.deliver_one(receiver.drone_id)

    print(f"Initialized {len(registry.agents)} independent drone agents.")
    for agent in registry.agents.values():
        print(
            f"{agent.drone_id}: status={agent.state.operational_status.value}, "
            f"battery={agent.state.battery_percentage:.1f}%, "
            f"neighbors={len(agent.state.neighboring_agents)}, "
            f"peer_observations={len(agent.state.peer_observations)}"
        )
    print(f"Message {message.message_id} delivered from {sender.drone_id} to {receiver.drone_id}.")


if __name__ == "__main__":
    asyncio.run(run_demo())\n