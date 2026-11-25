"""How long the service takes to notice a dead Worker when an Activity heartbeats.

The Activity calls heartbeat() once a second with a 10-second Heartbeat
Timeout (scaled down from the 30 seconds in the lesson). The Worker is killed
about 5 seconds into the Activity. A second process with no Worker polls
describe and reports the last heartbeat the service recorded and the moment
the attempt number changes.

  worker    start the Workflow and run a Worker until killed
  observe   no Worker; print pending-Activity changes for 25 seconds

To run (dev server on port 7244 so it does not collide with a default one):

  temporal server start-dev --port 7244 --ui-port 8244 --headless &
  uv run --python 3.12 --with temporalio python experiments/heartbeat_detection.py worker &
  sleep 6; pkill -9 -f "heartbeat_detection.py worker"; date -u +%H:%M:%S
  uv run --python 3.12 --with temporalio python experiments/heartbeat_detection.py observe

Observed 2026-11-25 with temporalio 1.37.0 and Temporal CLI 1.10.1 (server
1.32.2): the Activity began at :18.578 and the Worker was killed about 5.5
seconds later, after six heartbeat() calls. The service had recorded only the
first (last_heartbeat :18.579, details=0). The attempt changed to 2 with
"activity Heartbeat timeout" at :28.67, which is 10 seconds after that first
heartbeat and about 4.5 seconds after the kill. So the timeout runs from the
last heartbeat that reached the service, and throttling (80% of the Heartbeat
Timeout) decides which one that is.
"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone

from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.common import RetryPolicy
from temporalio.worker import Worker

ADDRESS = "localhost:7244"
TASK_QUEUE = "heartbeat-detection"
WORKFLOW_ID = "heartbeat-detection-1"


def clock(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%H:%M:%S.%f")[:-3]


@activity.defn
async def slow_job() -> None:
    print(f"activity attempt {activity.info().attempt} began at {clock(datetime.now(timezone.utc))}", flush=True)
    for second in range(120):
        activity.heartbeat(second)
        await asyncio.sleep(1)


@workflow.defn
class HeartbeatingWorkflow:
    @workflow.run
    async def run(self) -> None:
        await workflow.execute_activity(
            slow_job,
            start_to_close_timeout=timedelta(seconds=300),
            heartbeat_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(initial_interval=timedelta(seconds=1), backoff_coefficient=1.0),
        )


async def main(mode: str) -> None:
    client = await Client.connect(ADDRESS)
    if mode == "worker":
        worker = Worker(client, task_queue=TASK_QUEUE, workflows=[HeartbeatingWorkflow], activities=[slow_job])
        async with worker:
            await client.start_workflow(HeartbeatingWorkflow.run, id=WORKFLOW_ID, task_queue=TASK_QUEUE)
            await asyncio.sleep(3600)
    else:
        handle = client.get_workflow_handle(WORKFLOW_ID)
        seen = None
        for _ in range(100):
            pending = (await handle.describe()).raw_description.pending_activities
            if pending:
                p = pending[0]
                beat = clock(p.last_heartbeat_time.ToDatetime(timezone.utc)) if p.HasField("last_heartbeat_time") else "none"
                details = p.heartbeat_details.payloads[0].data.decode() if p.heartbeat_details.payloads else "none"
                state = (p.attempt, p.state, beat, details, p.last_failure.message)
                if state != seen:
                    seen = state
                    print(f"{clock(datetime.now(timezone.utc))}  attempt={p.attempt} state={p.state} "
                          f"last_heartbeat={beat} details={details} last_failure={p.last_failure.message!r}", flush=True)
            await asyncio.sleep(0.25)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
