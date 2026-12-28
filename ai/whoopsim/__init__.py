"""Mini simulator for the AI pilot: whoop in Angle mode, gates, gate-mask camera, Gymnasium env."""
from .env import GateEnv, TRACKS
from gymnasium.envs.registration import register

register(id='WhoopGates-v0', entry_point='whoopsim.env:GateEnv')
