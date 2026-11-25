"""What replay does when a Timer is added in front of one already in history.

Scaled-down version of the Learning 1 scenario: 8 seconds stands in for the
30-day Timer, 1 second for the 1-minute sleep added by the code change.

  v1     start the Workflow with the original code and run a Worker until killed
  v2     run a Worker with the changed code, wait for the result, print history

To run (dev server on port 7244 so it does not collide with a default one):

  temporal server start-dev --port 7244 --ui-port 8244 --headless &
  uv run --python 3.12 --with temporalio python experiments/timer_replay.py v1 &
  sleep 5; pkill -9 -f "timer_replay.py v1"     # the Worker dies without warning
  sleep 17                                      # Timer fires, sticky task times out
  uv run --python 3.12 --with temporalio python experiments/timer_replay.py v2

Observed 2026-11-25 with temporalio 1.37.0 and Temporal CLI 1.10.1 (server
1.32.2): no non-determinism error. The 1-second sleep bound to the 8-second
Timer already in history, and the 8-second sleep started a second Timer, so
the Activity ran 8 seconds late. The history also showed the sticky Workflow
Task timing out (schedule-to-start, 10 seconds with this SDK) and being
rescheduled on the normal queue.
"""
import asyncio
import sys
from datetime import timedelta

from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Worker

ADDRESS = "localhost:7244"
TASK_QUEUE = "reminders"
WORKFLOW_ID = "reminder-1"


@activity.defn
async def send_reminder() -> str:
    return "sent"


@workflow.defn(name="ReminderWorkflow")
class ReminderV1:
    @workflow.run
    async def run(self) -> str:
        await asyncio.sleep(8)
        return await workflow.execute_activity(
            send_reminder, start_to_close_timeout=timedelta(seconds=10)
        )


@workflow.defn(name="ReminderWorkflow")
class ReminderV2:
    @workflow.run
    async def run(self) -> str:
        await asyncio.sleep(1)
        await asyncio.sleep(8)
        return await workflow.execute_activity(
            send_reminder, start_to_close_timeout=timedelta(seconds=10)
        )


def describe(event) -> str:
    name = event.WhichOneof("attributes")
    attrs = getattr(event, name)
    extra = ""
    if name == "timer_started_event_attributes":
        extra = f"timer_id={attrs.timer_id} duration={attrs.start_to_fire_timeout.ToTimedelta()}"
    elif name == "timer_fired_event_attributes":
        extra = f"timer_id={attrs.timer_id}"
    elif name == "workflow_task_scheduled_event_attributes":
        kind = {1: "NORMAL", 2: "STICKY"}.get(attrs.task_queue.kind, attrs.task_queue.kind)
        extra = f"queue_kind={kind}"
    elif name == "workflow_task_timed_out_event_attributes":
        extra = f"timeout_type={attrs.timeout_type}"
    elif name == "workflow_task_failed_event_attributes":
        extra = f"cause={attrs.cause} {attrs.failure.message[:120]}"
    t = event.event_time.ToDatetime().strftime("%H:%M:%S.%f")[:-3]
    return f"{event.event_id:>3}  {t}  {name.replace('_event_attributes', ''):<32} {extra}"


async def main(mode: str) -> None:
    client = await Client.connect(ADDRESS)
    if mode == "v1":
        worker = Worker(client, task_queue=TASK_QUEUE, workflows=[ReminderV1], activities=[send_reminder])
        async with worker:
            await client.start_workflow("ReminderWorkflow", id=WORKFLOW_ID, task_queue=TASK_QUEUE)
            print("v1 started workflow; worker running until killed", flush=True)
            await asyncio.sleep(3600)
    else:
        handle = client.get_workflow_handle(WORKFLOW_ID)
        worker = Worker(client, task_queue=TASK_QUEUE, workflows=[ReminderV2], activities=[send_reminder])
        async with worker:
            try:
                result = await asyncio.wait_for(handle.result(), timeout=40)
                print(f"v2 result: {result}")
            except asyncio.TimeoutError:
                print("v2: workflow did not complete within 40s")
        async for event in handle.fetch_history_events():
            print(describe(event))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
