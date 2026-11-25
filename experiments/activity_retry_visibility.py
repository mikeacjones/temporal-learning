"""What the Event History shows when a Workflow closes while an Activity is retrying.

The Workflow starts an Activity that always fails, does not wait for it,
sleeps 4 seconds and returns. The script prints the pending Activity as the
service describes it mid-run, then the history and the pending Activities
after the Workflow has closed.

To run (dev server on port 7244 so it does not collide with a default one):

  temporal server start-dev --port 7244 --ui-port 8244 --headless &
  uv run --python 3.12 --with temporalio python experiments/activity_retry_visibility.py

Observed 2026-11-25 with temporalio 1.37.0 and Temporal CLI 1.10.1 (server
1.32.2): the history contains ActivityTaskScheduled and nothing else for the
Activity; no ActivityTaskStarted or ActivityTaskFailed was ever written, and
the Workflow completed. Describe mid-run showed one pending Activity with
attempt=4 and the last failure message. Describe immediately after the
Workflow closed still returned that pending Activity (attempt=5). Not checked:
how long it stays visible after close, or whether Temporal Cloud matches.
"""
import asyncio
from datetime import timedelta

from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.common import RetryPolicy
from temporalio.worker import Worker

ADDRESS = "localhost:7244"
TASK_QUEUE = "retry-visibility"
WORKFLOW_ID = "retry-visibility-1"


@activity.defn
async def always_fails() -> None:
    raise RuntimeError(f"downstream unavailable (attempt {activity.info().attempt})")


@workflow.defn
class AbandonRetryingActivity:
    @workflow.run
    async def run(self) -> str:
        workflow.start_activity(
            always_fails,
            start_to_close_timeout=timedelta(seconds=5),
            retry_policy=RetryPolicy(initial_interval=timedelta(seconds=1), backoff_coefficient=1.0),
        )
        await workflow.sleep(4)
        return "returned without waiting for the Activity"


def print_pending(label: str, description) -> None:
    pending = description.raw_description.pending_activities
    print(f"--- {label}: {len(pending)} pending Activity(ies)")
    for p in pending:
        print(f"    type={p.activity_type.name} state={p.state} attempt={p.attempt} "
              f"last_failure={p.last_failure.message!r}")


async def main() -> None:
    client = await Client.connect(ADDRESS)
    worker = Worker(client, task_queue=TASK_QUEUE, workflows=[AbandonRetryingActivity], activities=[always_fails])
    async with worker:
        handle = await client.start_workflow(AbandonRetryingActivity.run, id=WORKFLOW_ID, task_queue=TASK_QUEUE)
        await asyncio.sleep(2.5)
        print_pending("describe while running", await handle.describe())
        print(f"--- result: {await handle.result()}")
    print_pending("describe after close", await handle.describe())
    print("--- event history")
    async for event in handle.fetch_history_events():
        name = event.WhichOneof("attributes").replace("_event_attributes", "")
        print(f"{event.event_id:>3}  {event.event_time.ToDatetime().strftime('%H:%M:%S.%f')[:-3]}  {name}")


if __name__ == "__main__":
    asyncio.run(main())
