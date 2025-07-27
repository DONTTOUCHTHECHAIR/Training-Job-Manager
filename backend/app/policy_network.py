import modal

image = modal.Image.debian_slim().pip_install(
    "torch",
    "boto3",
    "supabase",
    "python-dotenv"
)

app = modal.App("job-processor")

@app.function(
    image=image,
    secrets=[modal.Secret.from_name("s-m-secrets")],
    timeout=3600
)
def train_model(job_id):
    import torch
    from torch import nn
    import random, time, os
    from supabase import create_client
    from dotenv import load_dotenv
    import json

    load_dotenv()

    SUPABASE_URL = os.environ["SUPABASE_URL"]
    SUPABASE_KEY = os.environ["SUPABASE_KEY"]

    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    # Fetch job details from Supabase
    job_data = supabase.table("job_status").select("*").eq("id", job_id).execute().data[0]
    if not job_data:
        raise ValueError(f"Job {job_id} not found in Supabase")
    
    # Set job status to started
    supabase.table("job_status").update({
        "status": "Training",
        "progress": 1
    }).eq("id", job_id).execute()
    
    payload = json.loads(job_data["details"])
    episodes = int(payload.get("episodes", 100))

    class PolicyNetwork(nn.Module):
        def __init__(self):
            super().__init__()
            self.layer = nn.Sequential(
                nn.Linear(1, 64),
                nn.ReLU(),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Linear(32, 1),
                nn.Tanh()
            )

        def forward(self, x):
            return self.layer(x)

    def simulate_step(state, action, step_number, dt=0.1):
        distance = state.item()
        speed = action.item()
        new_distance = distance - speed * dt
        done = False
        reward = 0
        if new_distance <= 0:
            reward = -10
            new_distance = 0
        elif new_distance < 0.3:
            reward = 15
        else:
            reward = -1
        step_number += 1
        if step_number >= max_steps:
            done = True
        next_state = torch.tensor([new_distance], dtype=torch.float32)
        return next_state, reward, done

    def select_action(state, net):
        action_mean = net(state)
        dist = torch.distributions.Normal(action_mean, torch.tensor([0.3]))
        action = dist.sample().clamp(-1, 1)
        log_prob = dist.log_prob(action)
        return action, log_prob

    def save_model(net, filename):
        torch.save(net.state_dict(), filename)
        with open(filename, 'rb') as f:
            data = f.read()
        try:
            supabase.storage.from_("models").update(filename, data)
        except Exception:
            supabase.storage.from_("models").upload(filename, data)

    def load_model(net, filename):
        try:
            res = supabase.storage.from_("models").download(filename)
            if isinstance(res, dict) and res.get("error"):
                return
            with open(filename, 'wb') as f:
                f.write(res)
            state_dict = torch.load(filename)
            net.load_state_dict(state_dict)
        except:
            pass

    max_steps = 25
    
    net = PolicyNetwork()
    load_model(net, "policy_network.pth")
    optimizer = torch.optim.Adam(net.parameters(), lr=1e-4)
    gamma = 0.99

    total_rewards = []
    last_update = time.time()

    for episode in range(episodes):
        state = torch.tensor([random.uniform(0.5, 1.0)], dtype=torch.float32)
        done = False
        step_number = 0
        log_probs = []
        rewards = []

        while not done:
            action, log_prob = select_action(state, net)
            next_state, reward, done = simulate_step(state, action, step_number)
            log_probs.append(log_prob)
            rewards.append(reward)
            state = next_state
            step_number += 1

        returns = []
        R = 0
        for r in reversed(rewards):
            R = r + gamma * R
            returns.insert(0, R)
        returns = torch.tensor(returns)
        returns = returns - returns.mean()

        loss = 0
        for log_prob, R in zip(log_probs, returns):
            loss -= log_prob.sum() * R

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_reward = sum(rewards)
        total_rewards.append(total_reward)

        now = time.time()
        if now - last_update >= 5 or episode == episodes - 1:
            pct = int(((episode + 1) / episodes) * 100)
            supabase.table("job_status").update({
                "progress": pct
            }).eq("id", job_id).execute()
            last_update = now

    save_model(net, "policy_network.pth")

    supabase.table("job_status").update({
        "status": "Completed",
        "progress": 100
    }).eq("id", job_id).execute()

    tail_rewards = total_rewards[-max(1, episodes // 10):]
    return sum(tail_rewards) / len(tail_rewards)
