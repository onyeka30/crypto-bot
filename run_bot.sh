#!/bin/bash
# Navigate to the bot directory
cd /home/onyeka/crypto-bot

# Activate virtual environment
source venv/bin/activate

# Export .env variables into environment
export $(grep -v '^#' .env | xargs)

# Run bot
python bot.py
