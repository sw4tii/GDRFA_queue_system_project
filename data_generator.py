import pandas as pd
import numpy as np
import random

def generate_dummy_data(n=1000):
    data = []

    for _ in range(n):
        age = random.randint(18, 80)
        health_issues = random.choice([0, 1])  # 0 = no, 1 = yes
        service_type = random.choice(["renewal", "application", "inquiry"])
        queue_length = random.randint(1, 30)
        checkin_hour = random.randint(8, 17)  # working hours

        # Simulate wait time (our target variable)
        base_time = queue_length * random.uniform(1.5, 3.0)
        service_factor = {"renewal": 5, "application": 10, "inquiry": 3}[service_type]
        health_factor = -5 if health_issues else 0
        age_factor = 2 if age > 65 else 0

        wait_time = base_time + service_factor + health_factor + age_factor
        wait_time = max(1, int(wait_time))  # Ensure positive, round

        data.append([age, health_issues, service_type, queue_length, checkin_hour, wait_time])

    df = pd.DataFrame(data, columns=["age", "health_issues", "service_type", "queue_length", "checkin_hour", "wait_time"])
    return df

if __name__ == "__main__":
    df = generate_dummy_data(1000)
    print(df.head())
    df.to_csv("dummy_queue_data.csv", index=False)
    print("✅ Dummy data saved to dummy_queue_data.csv")
