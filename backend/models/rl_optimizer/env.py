import gym
from gym import spaces
import numpy as np

class ClassroomEnv(gym.Env):
    def __init__(self):
        super(ClassroomEnv, self).__init__()

        # State: [current, predicted, engagement, capacity]
        self.observation_space = spaces.Box(
            low=0, high=100, shape=(4,), dtype=np.float32
        )

        # Actions
        self.action_space = spaces.Discrete(4)

        self.capacity = 40

    def step(self, action):
        current, predicted, engagement, capacity = self.state

        reward = 0

        if predicted <= capacity:
            reward += 10
        else:
            reward -= 10

        if engagement < 0.4:
            reward -= 5

        done = True
        return self.state, reward, done, {}

    def reset(self):
        self.state = np.array([
            np.random.randint(10, 45),   # current
            np.random.randint(10, 45),   # predicted
            np.random.uniform(0.2, 0.9), # engagement
            self.capacity
        ], dtype=np.float32)

        return self.state
