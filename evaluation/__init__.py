"""WriteWise evaluation framework. Development tooling only: never imported by the application.

Start with evaluation/README.md. Free by default: nothing here can reach an AI provider unless the mode is
"live" and the owner has written an authorisation file for exactly that batch.
"""
if not __debug__:
    raise SystemExit("The evaluation framework does not run with python -O or PYTHONOPTIMIZE: they remove checks it relies on.")
