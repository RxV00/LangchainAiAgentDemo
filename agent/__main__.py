"""Allow running the agent as a module."""

from agent.app.main import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main())