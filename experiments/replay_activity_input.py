"""Whether replay compares the input of an Activity with the one in history.

A Workflow charges 100, sleeps 2 seconds and waits for a Signal. A second
Worker then replays it with changed code: the same Activity type, but three
arguments of other types where there was one integer, and a 4-second sleep.
A third version, which schedules a different Activity type, is replayed
against the same history as a control.

To run (dev server on port 7244 so it does not collide with a default one):

  temporal server start-dev --port 7244 --ui-port 8244 --headless &
  uv run --python 3.12 --with temporalio python experiments/replay_activity_input.py

Observed 2026-11-30 with temporalio 1.37.0 and Temporal CLI 1.10.1 (server
1.32.2): the v2 replay raised no non-determinism error. The history still
held input ['100'] and a 2-second Timer, the Activity body did not run again,
and the v2 code received the recorded result 'charged 100' while believing it
had passed three other arguments. The control failed with "[TMPRL1100]
Nondeterminism error: Activity type of scheduled event 'charge' does not
match activity type of activity command 'refund'". So replay compares the
Activity type, and not the number, types or values of the arguments.
"""
import asyncio
from datetime import timedelta

from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Replayer, Worker

ADDRESS = "localhost:7244"
TASK_QUEUE = "replay-activity-input"
WORKFLOW_ID = "replay-activity-input-1"
TIMEOUT = timedelta(seconds=30)


@activity.defn(name="charge")
async def charge_v1(amount: int) -> str:
    print(f"  activity body ran: charge({amount!r})", flush=True)
    return f"charged {amount}"


@activity.defn(name="charge")
async def charge_v2(amount: str, currency: str, options: dict) -> str:
    print(f"  activity body ran: charge({amount!r}, {currency!r}, {options!r})", flush=True)
    return f"charged {amount} {currency}"


class Approvable:
    def __init__(self) -> None:
        self.approved = False

    @workflow.signal
    def approve(self) -> None:
        self.approved = True


@workflow.defn(name="ChargeWorkflow")
class ChargeV1(Approvable):
    @workflow.run
    async def run(self) -> str:
        receipt = await workflow.execute_activity(charge_v1, 100, start_to_close_timeout=TIMEOUT)
        await asyncio.sleep(2)
        await workflow.wait_condition(lambda: self.approved)
        return f"v1 code passed 100; Activity result seen by the code: {receipt!r}"


@workflow.defn(name="ChargeWorkflow")
class ChargeV2(Approvable):
    @workflow.run
    async def run(self) -> str:
        args = ["one hundred and twenty", "EUR", {"tip": True}]
        receipt = await workflow.execute_activity(charge_v2, args=args, start_to_close_timeout=TIMEOUT)
        await asyncio.sleep(4)
        await workflow.wait_condition(lambda: self.approved)
        return f"v2 code passed {args!r}; Activity result seen by the code: {receipt!r}"


@workflow.defn(name="ChargeWorkflow")
class ChargeV3(Approvable):
    @workflow.run
    async def run(self) -> str:
        receipt = await workflow.execute_activity("refund", 100, start_to_close_timeout=TIMEOUT)
        await asyncio.sleep(2)
        await workflow.wait_condition(lambda: self.approved)
        return receipt


def describe(event) -> str:
    name = event.WhichOneof("attributes")
    attrs = getattr(event, name)
    extra = ""
    if name == "activity_task_scheduled_event_attributes":
        payloads = [p.data.decode() for p in attrs.input.payloads]
        extra = f"type={attrs.activity_type.name} input={payloads}"
    elif name == "timer_started_event_attributes":
        extra = f"duration={attrs.start_to_fire_timeout.ToTimedelta()}"
    elif name == "workflow_task_failed_event_attributes":
        extra = f"cause={attrs.cause} {attrs.failure.message[:120]}"
    return f"{event.event_id:>3}  {name.replace('_event_attributes', ''):<32} {extra}"


async def main() -> None:
    client = await Client.connect(ADDRESS)

    print("v1 Worker: run until the Workflow is waiting for the Signal")
    async with Worker(client, task_queue=TASK_QUEUE, workflows=[ChargeV1], activities=[charge_v1]):
        handle = await client.start_workflow("ChargeWorkflow", id=WORKFLOW_ID, task_queue=TASK_QUEUE)
        await asyncio.sleep(5)

    print("v2 Worker: new Worker, empty cache, so the Signal forces a replay from the start")
    async with Worker(client, task_queue=TASK_QUEUE, workflows=[ChargeV2], activities=[charge_v2]):
        await handle.signal("approve")
        try:
            print("  result:", await asyncio.wait_for(handle.result(), timeout=30))
        except asyncio.TimeoutError:
            print("  no result within 30s")

    print("history:")
    async for event in handle.fetch_history_events():
        print(describe(event))

    print("control: replay the same history with code that schedules Activity type 'refund'")
    try:
        await Replayer(workflows=[ChargeV3]).replay_workflow(await handle.fetch_history())
        print("  replayed without error")
    except Exception as err:
        print(f"  {type(err).__name__}: {str(err)[:300]}")


if __name__ == "__main__":
    asyncio.run(main())
