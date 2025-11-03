from locust import HttpUser, task, between

class MonitorUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def test_endpoint(self):
        headers = {"Host": "demo.local"}
        response = self.client.get("/", headers=headers)
        
        # Print response to monitor version changes
        if "BLUE" in response.text:
            print("Response from BLUE version")
        elif "GREEN" in response.text:
            print("Response from GREEN version")