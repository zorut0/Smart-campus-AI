import numpy as np
from env import ClassroomEnv
from agent import build_model

env = ClassroomEnv()
model = build_model()

episodes = 200

for ep in range(episodes):
    state = env.reset()
    state = state.reshape(1, 4)

    action = np.argmax(model.predict(state, verbose=0))
    next_state, reward, done, _ = env.step(action)

    target = model.predict(state, verbose=0)
    target[0][action] = reward

    model.fit(state, target, verbose=0)

    if ep % 20 == 0:
        print(f"Episode {ep}, Reward: {reward}")

model.save("models/rl_optimizer/dqn_model.h5")
