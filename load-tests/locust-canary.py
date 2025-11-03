from locust import HttpUser, task, between

class CanaryUser(HttpUser):
    wait_time = between(1, 2)
    
    @task
    def test_canary_endpoint(self):
        headers = {"Host": "canary.local"}
        response = self.client.get("/", headers=headers)
        
        # Track canary vs stable responses
        if "BLUE" in response.text:
            print("Response from STABLE (Blue) version")
        elif "GREEN" in response.text:
            print("Response from CANARY (Green) version")
        
        assert response.status_code == 200