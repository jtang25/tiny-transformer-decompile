"""Fixed exploratory programs on CPU. Inputs are IDs [B,T] and raw residuals [B,T,D]."""
import torch
import torch.nn.functional as F


def previous_and_recent(ids):
    t = torch.arange(ids.shape[1])
    previous = (t[:, None] - 1).clamp(min=0) == t
    lag = t[:, None] - t
    recent = (0.5 ** lag.clamp(min=0)) * (lag >= 0)
    recent = recent / recent.sum(-1, keepdim=True)
    return (0.75 * previous.float() + 0.25 * recent).expand(len(ids), -1, -1)


def full_write(ids, residual):
    z = F.layer_norm(residual, (residual.shape[-1],), weight=None, bias=None)
    return 0.01 * z - 0.005 * (previous_and_recent(ids) @ z)
