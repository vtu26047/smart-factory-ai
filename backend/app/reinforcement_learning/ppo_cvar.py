"""
PPO and Risk-Sensitive PPO-CVaR Reinforcement Learning Implementation.
PyTorch-based Actor-Critic with Action Masking, Empirical VaR/CVaR, and Tail-Weighted Advantage Scaling.

Objective:
  G_n = alpha1 * Makespan + alpha2 * Weighted Tardiness + alpha3 * Total Machine Idle Time
  VaR_beta(G) = beta-quantile of sampled episode costs
  CVaR_beta(G) = E[G | G >= VaR_beta(G)]
  J = (1 - lambda) * E[G] + lambda * CVaR_beta(G)
  omega_n = (1 - lambda) + lambda / (1 - beta) * I(G_n >= VaR_beta(G))
  A_n,t_weighted = omega_n * A_n,t

When lambda = 0: omega_n = 1 for all episodes -> Standard PPO.
"""

import os
import sys
import time
import math
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical

from app.simulation.environment import JobShopEnv


# ─────────────────────────────────────────────────────────────────────────────
# Risk Computation Utilities
# ─────────────────────────────────────────────────────────────────────────────

def calculate_var_cvar(costs: List[float], beta: float = 0.90) -> Tuple[float, float]:
    """
    Computes empirical Value-at-Risk (VaR) and Conditional Value-at-Risk (CVaR).
    Handles tie-breaking and small sample edge cases cleanly.
    """
    if not costs:
        return 0.0, 0.0

    costs_arr = np.array(costs, dtype=np.float64)
    var = float(np.percentile(costs_arr, beta * 100.0))
    tail_costs = costs_arr[costs_arr >= var]
    cvar = float(np.mean(tail_costs)) if len(tail_costs) > 0 else var
    return round(var, 2), round(cvar, 2)


def compute_episode_weights(costs: List[float], beta: float = 0.90, lam: float = 0.50) -> np.ndarray:
    """
    Computes tail-weighting coefficients omega_n for each episode.
    omega_n = (1 - lambda) + lambda / (1 - beta) * I(G_n >= VaR_beta)

    When lambda = 0, omega_n = 1.0 for all n, exactly recovering Standard PPO.
    """
    if not costs:
        return np.array([], dtype=np.float32)

    n = len(costs)
    if lam == 0.0:
        return np.ones(n, dtype=np.float32)

    var, _ = calculate_var_cvar(costs, beta=beta)
    costs_arr = np.array(costs, dtype=np.float32)
    tail_factor = lam / max(1e-6, 1.0 - beta)
    indicator = (costs_arr >= var).astype(np.float32)

    omega = (1.0 - lam) + tail_factor * indicator
    # Normalize so that mean(omega) == 1.0 to preserve advantage scale
    mean_w = np.mean(omega)
    if mean_w > 1e-8:
        omega = omega / mean_w
    return omega.astype(np.float32)


# ─────────────────────────────────────────────────────────────────────────────
# Neural Network: Masked Actor-Critic
# ─────────────────────────────────────────────────────────────────────────────

class ActorCritic(nn.Module):
    """
    Dual-headed Actor-Critic MLP network with action masking.
    Shared representation layer -> Actor logits + Critic State-Value V(s).
    """

    def __init__(self, obs_dim: int, act_dim: int, hidden_dim: int = 128):
        super().__init__()
        self.obs_dim = obs_dim
        self.act_dim = act_dim

        # Shared feature extractor
        self.shared = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
        )

        # Actor head (action logits)
        self.actor = nn.Linear(hidden_dim, act_dim)

        # Critic head (state value)
        self.critic = nn.Linear(hidden_dim, 1)

        # Orthogonal weight initialization
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.orthogonal_(m.weight, gain=np.sqrt(2))
                nn.init.constant_(m.bias, 0.0)
        nn.init.orthogonal_(self.actor.weight, gain=0.01)
        nn.init.orthogonal_(self.critic.weight, gain=1.0)

    def forward(self, obs: torch.Tensor, mask: Optional[torch.Tensor] = None) -> Tuple[Categorical, torch.Tensor]:
        features = self.shared(obs)
        logits = self.actor(features)

        # Action masking: set invalid actions to large negative value (-1e8)
        if mask is not None:
            mask_bool = mask.bool()
            # If all are false, make WAIT (last action) valid
            if not mask_bool.any():
                mask_bool[-1] = True
            logits = torch.where(mask_bool, logits, torch.tensor(-1e8, device=logits.device, dtype=logits.dtype))

        dist = Categorical(logits=logits)
        value = self.critic(features).squeeze(-1)
        return dist, value

    def evaluate_actions(
        self, obs: torch.Tensor, actions: torch.Tensor, masks: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        features = self.shared(obs)
        logits = self.actor(features)

        if masks is not None:
            logits = torch.where(masks.bool(), logits, torch.tensor(-1e8, device=logits.device, dtype=logits.dtype))

        dist = Categorical(logits=logits)
        log_probs = dist.log_prob(actions)
        entropy = dist.entropy()
        values = self.critic(features).squeeze(-1)
        return log_probs, values, entropy


# ─────────────────────────────────────────────────────────────────────────────
# Policy Wrapper for Inference
# ─────────────────────────────────────────────────────────────────────────────

class SchedulingPolicy:
    def __init__(self, model: ActorCritic):
        self.model = model
        self.model.eval()

    def select_action(self, obs: np.ndarray, action_mask: np.ndarray, deterministic: bool = True) -> int:
        with torch.no_grad():
            obs_t = torch.tensor(obs, dtype=torch.float32).unsqueeze(0)
            mask_t = torch.tensor(action_mask, dtype=torch.bool).unsqueeze(0)
            dist, _ = self.model(obs_t, mask_t)

            if deterministic:
                # Argmax over valid logits
                action = int(torch.argmax(dist.logits).item())
            else:
                action = int(dist.sample().item())
            return action


# ─────────────────────────────────────────────────────────────────────────────
# Model Persistence
# ─────────────────────────────────────────────────────────────────────────────

def get_models_dir() -> Path:
    base = Path(__file__).resolve().parent.parent.parent
    p = base / "trained_models"
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_trained_model(model: ActorCritic, algorithm: str, metadata: Dict[str, Any]) -> str:
    models_dir = get_models_dir()
    version = time.strftime("%Y%m%d_%H%M%S")
    file_path = models_dir / f"{algorithm}_{version}.pt"

    payload = {
        "state_dict": model.state_dict(),
        "obs_dim": model.obs_dim,
        "act_dim": model.act_dim,
        "algorithm": algorithm,
        "version": version,
        "metadata": metadata,
    }

    torch.save(payload, file_path)

    # Save active link and dimension-tagged link
    active_path = models_dir / f"{algorithm}_active.pt"
    torch.save(payload, active_path)

    dim_path = models_dir / f"{algorithm}_obs{model.obs_dim}_act{model.act_dim}.pt"
    torch.save(payload, dim_path)

    return str(file_path)


def load_trained_model(algorithm: str, obs_dim: int, act_dim: int) -> Optional[SchedulingPolicy]:
    models_dir = get_models_dir()

    # Prioritize exact dimension match, then active model
    dim_path = models_dir / f"{algorithm}_obs{obs_dim}_act{act_dim}.pt"
    active_path = models_dir / f"{algorithm}_active.pt"

    target_path = None
    if dim_path.exists():
        target_path = dim_path
    elif active_path.exists():
        target_path = active_path
    else:
        pts = list(models_dir.glob(f"{algorithm}_*.pt"))
        if pts:
            target_path = sorted(pts)[-1]

    if target_path and target_path.exists():
        try:
            checkpoint = torch.load(target_path, map_location="cpu")
            cp_obs = checkpoint.get("obs_dim", obs_dim)
            cp_act = checkpoint.get("act_dim", act_dim)
            if cp_obs == obs_dim and cp_act == act_dim:
                model = ActorCritic(obs_dim=cp_obs, act_dim=cp_act)
                model.load_state_dict(checkpoint["state_dict"])
                return SchedulingPolicy(model)
        except Exception as ex:
            print(f"Error loading {algorithm} model from {target_path}: {ex}")

    # Fallback to dimension-safe model
    model = ActorCritic(obs_dim=obs_dim, act_dim=act_dim)
    return SchedulingPolicy(model)


# ─────────────────────────────────────────────────────────────────────────────
# PPO / PPO-CVaR Trainer
# ─────────────────────────────────────────────────────────────────────────────

class PPOTrainer:
    """
    Unified Trainer supporting:
    - Standard PPO (lambda = 0.0)
    - Risk-Sensitive PPO-CVaR (lambda > 0.0, beta in (0, 1))
    """

    def __init__(
        self,
        env: JobShopEnv,
        learning_rate: float = 3e-4,
        gamma: float = 0.99,
        gae_lambda: float = 0.95,
        clip_range: float = 0.2,
        entropy_coef: float = 0.01,
        value_coef: float = 0.5,
        batch_size: int = 64,
        n_epochs: int = 10,
        beta: float = 0.90,
        lam: float = 0.50,
        device: str = "cpu",
    ):
        self.env = env
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_range = clip_range
        self.entropy_coef = entropy_coef
        self.value_coef = value_coef
        self.batch_size = batch_size
        self.n_epochs = n_epochs
        self.beta = beta
        self.lam = lam
        self.device = torch.device(device)

        self.model = ActorCritic(obs_dim=env.obs_size, act_dim=env.max_actions).to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=learning_rate, eps=1e-5)

    def collect_rollout(self, num_episodes: int = 10) -> Dict[str, Any]:
        """Collects episodes and computes GAE advantages + episode weights."""
        episodes = []

        for _ in range(num_episodes):
            obs_list, act_list, rew_list, val_list, mask_list, logp_list = [], [], [], [], [], []
            obs, info = self.env.reset()
            done = False
            step_count = 0
            max_steps = self.env.num_jobs * self.env.num_machines * self.env.max_ops_per_job * 4

            while not done and step_count < max_steps:
                step_count += 1
                mask = info["action_mask"]

                obs_t = torch.tensor(obs, dtype=torch.float32, device=self.device).unsqueeze(0)
                mask_t = torch.tensor(mask, dtype=torch.bool, device=self.device).unsqueeze(0)

                with torch.no_grad():
                    dist, value = self.model(obs_t, mask_t)
                    action = dist.sample().item()
                    log_prob = dist.log_prob(torch.tensor(action, device=self.device)).item()

                next_obs, reward, terminated, truncated, info = self.env.step(action)
                done = terminated or truncated

                obs_list.append(obs)
                act_list.append(action)
                rew_list.append(reward)
                val_list.append(value.item())
                mask_list.append(mask)
                logp_list.append(log_prob)

                obs = next_obs

            # Calculate GAE for this episode
            T = len(rew_list)
            adv = np.zeros(T, dtype=np.float32)
            last_gae = 0.0

            for t in reversed(range(T)):
                next_val = 0.0 if t == T - 1 else val_list[t + 1]
                delta = rew_list[t] + self.gamma * next_val - val_list[t]
                last_gae = delta + self.gamma * self.gae_lambda * last_gae
                adv[t] = last_gae

            returns = adv + np.array(val_list, dtype=np.float32)
            ep_cost = self.env.calculate_episode_cost()

            episodes.append({
                "obs": np.array(obs_list, dtype=np.float32),
                "act": np.array(act_list, dtype=np.int64),
                "rew": np.array(rew_list, dtype=np.float32),
                "val": np.array(val_list, dtype=np.float32),
                "mask": np.array(mask_list, dtype=bool),
                "logp": np.array(logp_list, dtype=np.float32),
                "adv": adv,
                "ret": returns,
                "cost": ep_cost,
                "total_reward": sum(rew_list),
            })

        # Calculate CVaR statistics
        costs = [ep["cost"] for ep in episodes]
        var, cvar = calculate_var_cvar(costs, self.beta)
        weights = compute_episode_weights(costs, self.beta, self.lam)

        # Apply tail weighting to episode advantages
        for i, ep in enumerate(episodes):
            ep["weighted_adv"] = ep["adv"] * weights[i]

        return {
            "episodes": episodes,
            "costs": costs,
            "var": var,
            "cvar": cvar,
            "mean_cost": float(np.mean(costs)),
            "mean_reward": float(np.mean([ep["total_reward"] for ep in episodes])),
            "weights": weights.tolist(),
        }

    def train_step(self, rollout_data: Dict[str, Any]) -> Dict[str, float]:
        episodes = rollout_data["episodes"]
        if not episodes:
            return {}

        all_obs = np.concatenate([ep["obs"] for ep in episodes], axis=0)
        all_act = np.concatenate([ep["act"] for ep in episodes], axis=0)
        all_mask = np.concatenate([ep["mask"] for ep in episodes], axis=0)
        all_logp = np.concatenate([ep["logp"] for ep in episodes], axis=0)
        all_adv = np.concatenate([ep["weighted_adv"] for ep in episodes], axis=0)
        all_ret = np.concatenate([ep["ret"] for ep in episodes], axis=0)

        # Normalize advantages
        adv_mean, adv_std = all_adv.mean(), all_adv.std() + 1e-8
        all_adv = (all_adv - adv_mean) / adv_std

        N = len(all_obs)
        indices = np.arange(N)

        total_pi_loss = 0.0
        total_v_loss = 0.0
        total_entropy = 0.0
        n_updates = 0

        for _ in range(self.n_epochs):
            np.random.shuffle(indices)
            for start in range(0, N, self.batch_size):
                end = min(start + self.batch_size, N)
                batch_idx = indices[start:end]

                b_obs = torch.tensor(all_obs[batch_idx], dtype=torch.float32, device=self.device)
                b_act = torch.tensor(all_act[batch_idx], dtype=torch.int64, device=self.device)
                b_mask = torch.tensor(all_mask[batch_idx], dtype=torch.bool, device=self.device)
                b_old_logp = torch.tensor(all_logp[batch_idx], dtype=torch.float32, device=self.device)
                b_adv = torch.tensor(all_adv[batch_idx], dtype=torch.float32, device=self.device)
                b_ret = torch.tensor(all_ret[batch_idx], dtype=torch.float32, device=self.device)

                log_probs, values, entropy = self.model.evaluate_actions(b_obs, b_act, b_mask)

                # Policy Loss (PPO clipped objective)
                ratios = torch.exp(log_probs - b_old_logp)
                surr1 = ratios * b_adv
                surr2 = torch.clamp(ratios, 1.0 - self.clip_range, 1.0 + self.clip_range) * b_adv
                pi_loss = -torch.min(surr1, surr2).mean()

                # Value Loss
                v_loss = 0.5 * ((values - b_ret) ** 2).mean()

                # Entropy bonus
                entropy_loss = -entropy.mean()

                loss = pi_loss + self.value_coef * v_loss + self.entropy_coef * entropy_loss

                self.optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.model.parameters(), 0.5)
                self.optimizer.step()

                total_pi_loss += pi_loss.item()
                total_v_loss += v_loss.item()
                total_entropy += entropy.mean().item()
                n_updates += 1

        return {
            "policy_loss": total_pi_loss / max(1, n_updates),
            "value_loss": total_v_loss / max(1, n_updates),
            "entropy": total_entropy / max(1, n_updates),
            "mean_reward": rollout_data["mean_reward"],
            "mean_cost": rollout_data["mean_cost"],
            "var": rollout_data["var"],
            "cvar": rollout_data["cvar"],
        }
