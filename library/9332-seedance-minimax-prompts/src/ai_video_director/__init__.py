"""AI Video Director: unified director protocol + model-specific prompt compilers.

One VideoProjectSpec routes to exactly one model compiler (Seedance 2.5 or
MiniMax H3). Model capabilities are never shared across models.
"""

__version__ = "0.1.0"
