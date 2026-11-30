# One episode, step by step

Each episode runs in an ephemeral Docker container: it starts fresh for one task, has no network, and is removed after the episode. `fjallstation.Env()` is a small client. It does four steps that any program can do, in any language.

| Step | Who | What |
|---|---|---|
| 1 | your program | `POST /v1/tasks/sample` to the server. The answer is the task file. |
| 2 | your program | Start a container of the task image and give it the task file: `fjallstation-task start`. |
| 3 | the agent | Works in the container, in `/work`, as a normal user. |
| 4 | your program | `fjallstation-task submit` in the container tries the model and prints the result file. Send it to the address in it. The answer holds the reward. |

## A first episode with Python

With the example data and the server of the quick start:

```python
import fjallstation

env = fjallstation.Env()
task = env.reset("example-heated-room")  # a task and a fresh container
print(task.prompt)
print(env.exec("omc --version").output)  # your agent works in the container

model = """
model HeatedRoom
  Real T(start = 10, fixed = true);
  output Real T_room;
equation
  2e6*der(T) = 1500 - 100*T;
  T_room = T;
end HeatedRoom;
"""
result = env.step(model)                 # the container tries the model
print(result.reward, result.feedback)    # 1.0 correct
```

## The verifiable reward

A program checks each submitted model: OpenModelica compiles and simulates it, and a fixed rule compares its outputs with reference values. The reward has two parts, and `env.step()` returns both.

The OpenModelica part comes from the container and says how far the model got.

| The model | Value |
|---|---|
| is empty, does not load, or uses a forbidden text | 0 |
| loads, and the check fails | 0.1 |
| checks, but the simulation fails or stops early | 0.2 |
| simulates to the stop time | 0.3 |

The scorer part comes from the server. The server compares each required output with the reference values at the fixed time steps. The model is correct when the error of every output is at or below the limit of the task.

`result.reward` is 1.0 for a correct model. For every other model it is the OpenModelica part.

The container of the user simulates the model, and the server does not simulate it again. So the reward is a training signal, not a trusted score.

The full documents are on GitHub. [One episode, step by step](https://github.com/zengpz/fjallstation/blob/main/docs/protocol.md) has the same episode with a shell, who runs as whom, the server, and use on several machines. [The verifiable reward](https://github.com/zengpz/fjallstation/blob/main/docs/scoring.md) has each status and the full rule.
