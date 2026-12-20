

https://github.com/user-attachments/assets/fa390810-077a-45a7-b3bd-8f5291bc8283

# Mandi Price Bot

A Telegram bot that helps street food vendors decide what to buy each morning, using real daily mandi (crop market) prices from 2023 to 2026.

## Problem
Street food vendors buy vegetables every morning, but prices change daily. They have no quick way to know if today is a good day to buy or wait.

## What it does
- Shows today's price of a vegetable
- Compares it with last week's average
- Gives simple advice: buy, wait, or buy as usual
- Shows which market is cheapest

## Data
Real daily mandi prices from Chennai-region markets and six big Indian markets, 2023 to 2026.

##Demo
![Demo 1](demo1.jpeg)
![Demo 2](demo2.jpeg)

## How to run
1. Install Python
2. Run: pip install -r requirements.txt
3. Add your Telegram token in a .env file
4. Run: python src/bot.py

## Author
S B Janani, Team Tetris, B.Tech CSE
