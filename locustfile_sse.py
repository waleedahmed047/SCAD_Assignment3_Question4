
from locust import HttpUser, task, between
import random
import json
import time


class SSEUser(HttpUser):

    wait_time = between(1, 2)

    @task
    def receive_order_updates(self):

        order_id = random.randint(1, 50)
        received = 0

        with self.client.get(
            f"/stream?order_id={order_id}",
            stream=True,
            timeout=(5, 10),
            name="/stream",
            catch_response=True
        ) as response:

            try:
                for line in response.iter_lines():

                    if line and line.startswith(b"data:"):
                        data = json.loads(line[5:].decode())

                        delay = (
                            time.time() - data["changed_at"]
                        ) * 1000

                        self.environment.events.request.fire(
                            request_type="SSE_EVENT",
                            name="event staleness",
                            response_time=delay,
                            response_length=len(line),
                            exception=None,
                            context={}
                        )

                        received += 1

                        if received >= 3:
                            response.success()
                            break

                if received < 3:
                    response.failure("Less than 3 events received")

            except Exception as error:
                response.failure(str(error))
