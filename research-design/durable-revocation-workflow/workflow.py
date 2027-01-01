from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy
@workflow.defn
class Revocation:
    @workflow.run
    async def run(self, request: dict) -> dict:
        policy=RetryPolicy(initial_interval=timedelta(milliseconds=150),backoff_coefficient=1.0,maximum_attempts=5)
        await workflow.execute_activity('issuer_revoke',request,start_to_close_timeout=timedelta(seconds=3),schedule_to_close_timeout=timedelta(seconds=45),retry_policy=policy)
        return await workflow.execute_activity('resource_revoke',request,start_to_close_timeout=timedelta(seconds=3),schedule_to_close_timeout=timedelta(seconds=45),retry_policy=policy)
