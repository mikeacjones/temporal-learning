"""What happens between a Worker dying mid-Activity and the next attempt running.

Scaled-down version of the review question: Start-To-Close is 8 seconds (for
30), no Heartbeat Timeout, default Retry Policy. The first Activity Worker
starts 3 seconds after the Activity is scheduled, so "scheduled" and
"started" are different moments and the history shows which one the timeout
runs from. Everything in the first process is killed about 2 seconds into
attempt 1.

  first     start the Workflow, run a Workflow Worker, add an Activity Worker
            3 seconds later, run until killed
  second    run a healthy Worker, print pending-Activity changes as they
            happen, then the history

To run (dev server on port 7244 so it does not collide with a default one):

  temporal server start-dev --port 7244 --ui-port 8244 --headless &
  uv run --python 3.12 --with temporalio python experiments/activity_retry_dispatch.py first &
  sleep 6; pkill -9 -f "activity_retry_dispatch.py first"; date -u +%H:%M:%S
  uv run --python 3.12 --with temporalio python experiments/activity_retry_dispatch.py second

Observed 2026-11-30 with temporalio 1.37.0 and Temporal CLI 1.10.1 (server
1.32.2): scheduled :37.223, attempt 1 started :40.225, process killed :43.
Describe showed attempt 2 with "activity StartToClose timeout" by :48.409,
so the 8 seconds ran from the start (:48.2), not from the schedule (:45.2).
Attempt 2 was scheduled for :49.227, one second later, and its body began at
:49.230 on the second Worker. History length stayed at 5 the whole time: no
event and no Workflow Task between ActivityTaskScheduled and the close. The
one ActivityTaskStarted event was written at :49.229 with attempt=2. The
retry went to the normal Activity Task Queue with no wait; sticky queues
played no part in it.

Also seen: the Workflow Task after the Activity completed was recorded as
STICKY yet started 1 ms later on the second Worker, 6 seconds after the first
one died. The server source (transfer_queue_active_task_executor.go, v1.32.2)
has History push the task to the normal queue when Matching answers
StickyWorkerUnavailable, leaving the event as written. What makes Matching
give that answer was not checked.
"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone

from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Worker

ADDRESS = "localhost:7244"
TASK_QUEUE = "activity-retry-dispatch"
WORKFLOW_ID = "activity-retry-dispatch-1"


def clock(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%H:%M:%S.%f")[:-3]


def now() -> str:
    return clock(datetime.now(timezone.utc))


@activity.defn
async def slow_job() -> str:
    attempt = activity.info().attempt
    print(f"{now()}  activity body began, attempt {attempt}", flush=True)
    if attempt == 1:
        await asyncio.sleep(120)
    return f"done on attempt {attempt}"


@workflow.defn
class OneActivityWorkflow:
    @workflow.run
    async def run(self) -> str:
        return await workflow.execute_activity(slow_job, start_to_close_timeout=timedelta(seconds=8))


def describe(event) -> str:
    name = event.WhichOneof("attributes")
    attrs = getattr(event, name)
    extra = ""
    if name == "workflow_task_scheduled_event_attributes":
        kind = {1: "NORMAL", 2: "STICKY"}.get(attrs.task_queue.kind, attrs.task_queue.kind)
        extra = f"queue_kind={kind}"
    elif name == "workflow_task_timed_out_event_attributes":
        extra = f"timeout_type={attrs.timeout_type}"
    elif name == "activity_task_scheduled_event_attributes":
        extra = f"queue={attrs.task_queue.name} queue_kind={attrs.task_queue.kind}"
    elif name == "activity_task_started_event_attributes":
        extra = f"attempt={attrs.attempt} last_failure={attrs.last_failure.message!r}"
    return f"{event.event_id:>3}  {clock(event.event_time.ToDatetime(timezone.utc))}  {name.replace('_event_attributes', ''):<28} {extra}"


async def watch(handle) -> None:
    seen = None
    while True:
        desc = await handle.describe()
        pending = desc.raw_description.pending_activities
        if pending:
            p = pending[0]
            started = clock(p.last_started_time.ToDatetime(timezone.utc)) if p.HasField("last_started_time") else "none"
            state = (p.attempt, p.state, started, p.last_failure.message)
            if state != seen:
                seen = state
                print(f"{now()}  describe: attempt={p.attempt} state={p.state} "
                      f"scheduled={clock(p.scheduled_time.ToDatetime(timezone.utc))} last_started={started} "
                      f"last_failure={p.last_failure.message!r} history_length={desc.history_length}", flush=True)
        await asyncio.sleep(0.2)


async def main(mode: str) -> None:
    client = await Client.connect(ADDRESS)
    if mode == "first":
        async with Worker(client, task_queue=TASK_QUEUE, workflows=[OneActivityWorkflow]):
            await client.start_workflow(OneActivityWorkflow.run, id=WORKFLOW_ID, task_queue=TASK_QUEUE)
            await asyncio.sleep(3)
            async with Worker(client, task_queue=TASK_QUEUE, activities=[slow_job]):
                await asyncio.sleep(3600)
    else:
        handle = client.get_workflow_handle(WORKFLOW_ID)
        watcher = asyncio.create_task(watch(handle))
        async with Worker(client, task_queue=TASK_QUEUE, workflows=[OneActivityWorkflow], activities=[slow_job]):
            try:
                result = await asyncio.wait_for(handle.result(), timeout=60)
                print(f"{now()}  workflow result: {result}")
            except asyncio.TimeoutError:
                print("workflow did not complete within 60s")
        watcher.cancel()
        async for event in handle.fetch_history_events():
            print(describe(event))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
