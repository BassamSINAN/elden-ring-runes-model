"""
Runes are cash in your pocket: when should you go back to a Site of Grace?

A small model of Elden Ring's rune-loss mechanic, framed like the Baumol cash-management
problem from finance (trips to the bank vs the risk of holding cash).

Real data: the level-up cost formula (datamined, published on the Fextralife wiki).
Assumptions (illustrative, not game data): earning rate, death rate by skill, recovery
probability, time to walk back to a Site of Grace.
"""
import numpy as np


def level_cost(level):
    """Runes needed to go from `level` to `level + 1` (Fextralife wiki formula)."""
    x = max(0.0, (level + 81 - 92) * 0.02)
    return int((x + 0.1) * (level + 81) ** 2) + 1


# Everything below is measured in "levels' worth of runes" (multiples of the next level
# cost), so results do not depend on the character's level.
EARN_PER_MIN = 1 / 10     # assumption: a level-appropriate area pays one level every 10 min
TRIP_MIN = 2.0            # assumption: minutes lost going back to a grace to spend
RECOVERY_P = 0.7          # assumption: chance of getting back to your bloodstain alive
RECOVERY_MIN = 1.5        # assumption: minutes spent walking back to the bloodstain
SKILLS = {"Confident player (dies every 40 min)": 1 / 40,
          "Average player (every 15 min)": 1 / 15,
          "Struggling player (every 6 min)": 1 / 6}


def simulate(threshold, death_rate, recovery_p=RECOVERY_P, trip=TRIP_MIN,
             hours=40, n_paths=400, dt=0.05, seed=1):
    """Monte Carlo of a player who returns to grace once carrying `threshold` levels' worth.
    Returns (levels banked per hour, share of earned runes lost, mean runes at risk)."""
    rng = np.random.default_rng(seed)
    steps = int(hours * 60 / dt)
    carried = np.zeros(n_paths)
    banked = np.zeros(n_paths)
    earned = np.zeros(n_paths)
    lost = np.zeros(n_paths)
    busy = np.zeros(n_paths)          # minutes left walking (to grace or bloodstain)
    pending = np.zeros(n_paths)       # runes waiting at the bloodstain being walked to
    at_risk = 0.0
    for _ in range(steps):
        active = busy <= 0
        # finished a walk: collect pending runes (bloodstain) if any
        arrive = (busy > 0) & (busy - dt <= 0)
        carried[arrive] += pending[arrive]
        pending[arrive] = 0
        busy = np.maximum(busy - dt, 0)
        gain = np.where(active, EARN_PER_MIN * dt, 0.0)
        carried += gain
        earned += gain
        dies = active & (rng.random(n_paths) < death_rate * dt)
        # on death: carried runes drop; reach them again with prob recovery_p
        ok = dies & (rng.random(n_paths) < recovery_p)
        fail = dies & ~ok
        lost[fail] += carried[fail]
        pending[ok] = carried[ok]
        busy[ok] = RECOVERY_MIN
        carried[dies] = 0
        # bank at grace when the threshold is reached
        bank = active & ~dies & (carried >= threshold)
        banked[bank] += carried[bank]
        carried[bank] = 0
        busy[bank] = trip
        at_risk += carried.mean()
    return (banked.mean() / hours, lost.sum() / earned.sum(), at_risk / steps)


def baumol_threshold(death_rate, recovery_p=RECOVERY_P, trip=TRIP_MIN):
    """Square-root rule. Cost per minute of a threshold T (in levels' worth):
    trips g/T per minute, each losing `trip` minutes of earning g  -> g^2 * trip / T
    carrying T/2 on average, lost at rate death_rate * (1 - recovery_p) -> rate * T / 2
    Minimising gives T* = g * sqrt(2 * trip / (death_rate * (1 - recovery_p))), floored at 1
    because a level cannot be bought with less than its cost."""
    return max(1.0, EARN_PER_MIN * np.sqrt(2 * trip / (death_rate * (1 - recovery_p))))
