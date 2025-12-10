#!/bin/bash
set -e

# Activate Render’s auto-created virtual environment
source .venv/bin/activate

# Run the bot
python bot.py
