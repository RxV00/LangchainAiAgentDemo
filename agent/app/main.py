"""Main entry point for the agent system."""

import asyncio
import argparse
import sys
from pathlib import Path
import structlog

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agent.app.orchestrator import orchestrator
from agent.app.transcript import transcript_manager
from agent.app.state import AgentState

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.dev.ConsoleRenderer(colors=True)
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


async def run_task(brief: str, verbose: bool = False) -> AgentState:
    """Run a single task from brief to completion."""
    
    print(f"\n🚀 Starting task: {brief}")
    print("=" * 60)
    
    try:
        # Run the orchestrated task
        final_state = await orchestrator.run_task(brief)
        
        # Print summary
        transcript_manager.print_summary(final_state)
        
        # Save transcript and artifacts
        transcript_path = transcript_manager.save_transcript(final_state)
        artifacts = transcript_manager.save_artifacts(final_state)
        
        print(f"📁 Transcript saved: {transcript_path}")
        if artifacts:
            print(f"📎 Artifacts saved: {len(artifacts)} files")
        
        return final_state
        
    except Exception as e:
        logger.error("Task execution failed", error=str(e))
        print(f"❌ Task failed: {e}")
        raise


def list_transcripts():
    """List all saved task transcripts."""
    transcripts = transcript_manager.list_transcripts()
    
    if not transcripts:
        print("No transcripts found.")
        return
    
    print(f"\n📋 Found {len(transcripts)} transcripts:")
    print("-" * 80)
    
    for transcript in transcripts:
        status_icon = "✅" if transcript["success"] else "❌"
        print(f"{status_icon} {transcript['timestamp'][:19]} | {transcript['brief'][:50]}")
        print(f"   Status: {transcript['status']} | File: {Path(transcript['filepath']).name}")
        print()


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Multi-agent Claude system for test-driven development")
    parser.add_argument("--task", "-t", type=str, help="Task brief to execute")
    parser.add_argument("--list", "-l", action="store_true", help="List all saved transcripts")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--sample", "-s", action="store_true", help="Run the sample 'reverse words' task")
    
    args = parser.parse_args()
    
    if args.list:
        list_transcripts()
        return
    
    if args.sample:
        brief = "reverse words in a string"
    elif args.task:
        brief = args.task
    else:
        print("Usage: python -m agent.app.main --task 'your task here'")
        print("   or: python -m agent.app.main --sample")
        print("   or: python -m agent.app.main --list")
        return
    
    try:
        final_state = await run_task(brief, verbose=args.verbose)
        
        if final_state.success:
            print(f"\n✅ Task completed successfully!")
            sys.exit(0)
        else:
            print(f"\n❌ Task failed after {final_state.current_iteration} iterations")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Task interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error("Unexpected error", error=str(e))
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())