import pygame
import numpy as np
import random
import time

# --- Constants ---
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# --- Stock Market Class ---
class StockMarket:
    def __init__(self, stock_name, start_value, num_stocks):
        self.stock_name = stock_name
        self.inner_value = float(start_value)
        self.num_stocks = num_stocks
        self.market_price = float(start_value)
        self.price_history = []  # To store (open, high, low, close) for candlesticks

    def update_value(self):
        open_price = self.market_price
        high_price = open_price
        low_price = open_price

        total_change = 0
        for _ in range(100):  # 100 inner cycles
            change = random.uniform(-0.1, 0.1)
            current_simulated_price = self.inner_value + total_change + change
            total_change += change

            if current_simulated_price > high_price:
                high_price = current_simulated_price
            if current_simulated_price < low_price:
                low_price = current_simulated_price

        self.inner_value += total_change
        self.market_price = round(self.inner_value, 2)
        close_price = self.market_price

        # Add data for candlestick
        self.price_history.append((open_price, high_price, low_price, close_price))
        if len(self.price_history) > 100: # Keep the history to a manageable size
            self.price_history.pop(0)


# --- Trader Class ---
class Trader:
    def __init__(self, name, starting_capital):
        self.name = name
        self.cash = float(starting_capital)
        self.stocks_owned = 0
        self.initial_capital = float(starting_capital)
        self.in_trade = False
        self.entry_price = 0

    def get_portfolio_value(self, current_price):
        return self.cash + self.stocks_owned * current_price

    def trade(self, market):
        # 50% bet logic for buying
        if not self.in_trade:
            # The bot will only consider buying, as day trading short-selling is more complex
            if self.cash > 1:
                money_to_spend = self.cash * 0.50
                stocks_to_buy = money_to_spend / market.market_price
                self.stocks_owned += stocks_to_buy
                self.cash -= money_to_spend
                self.in_trade = True
                self.entry_price = market.market_price
                print(f"{self.name} BOUGHT {stocks_to_buy:.2f} shares @ {market.market_price:.2f} Rs.")

        # Exit condition (take profit or stop loss)
        else:
            current_value_of_investment = self.stocks_owned * market.market_price
            initial_value_of_investment = self.stocks_owned * self.entry_price

            # Avoid errors if for some reason the initial value is zero
            if initial_value_of_investment == 0:
                return

            profit_or_loss = current_value_of_investment - initial_value_of_investment

            # ################################################################## #
            # #################### MODIFIED SELLING LOGIC #################### #
            # ################################################################## #

            # Define take profit and stop loss thresholds based on percentages of the investment
            take_profit_threshold = initial_value_of_investment * 0.01  # 1% gain
            stop_loss_threshold = -(initial_value_of_investment * 0.005) # 0.5% loss

            # Check if either the profit or loss condition is met
            if profit_or_loss >= take_profit_threshold or profit_or_loss <= stop_loss_threshold:
                 if self.stocks_owned > 0:
                    self.cash += self.stocks_owned * market.market_price
                    print(f"{self.name} SOLD {self.stocks_owned:.2f} shares @ {market.market_price:.2f} Rs. | P/L: {profit_or_loss:.2f} Rs.")
                    self.stocks_owned = 0
                    self.in_trade = False
                    self.entry_price = 0

# --- Main Simulation ---
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Stock Market Simulation")
    font = pygame.font.SysFont('Arial', 24)
    small_font = pygame.font.SysFont('Arial', 18)
    clock = pygame.time.Clock()

    # Initialize Market and Trader
    market = StockMarket("ASSet", 100, 1000000)
    bot = Trader("BotZii", 1000)

    running = True
    last_trade_time = time.time()
    trade_interval = 5 # seconds

    num_rounds = 0
    max_rounds = 10

    while running and num_rounds < max_rounds:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Update ---
        market.update_value()

        current_time = time.time()
        if current_time - last_trade_time > trade_interval:
            # If bot is not in a trade, it will try to make one. This marks the start of a round.
            if not bot.in_trade:
                bot.trade(market)
            # If bot is in a trade, check if it should sell.
            else:
                bot.trade(market)
                # If the trade resulted in a sale, the round is over.
                if not bot.in_trade:
                    num_rounds += 1

            last_trade_time = current_time


        # --- Draw ---
        screen.fill(BLACK)

        # Draw Stock Info
        stock_text = font.render(f"Stock: {market.stock_name} | Price: {market.market_price:.2f} Rs", True, WHITE)
        screen.blit(stock_text, (20, 20))

        # Draw Candlestick Chart
        draw_candlestick_chart(screen, market.price_history)

        # Draw Trader Info
        draw_trader_info(screen, font, bot, market.market_price)

        # Display number of trades
        trades_text = font.render(f"Rounds: {num_rounds}/{max_rounds}", True, WHITE)
        screen.blit(trades_text, (SCREEN_WIDTH - 250, 20))


        pygame.display.flip()
        clock.tick(5) # Controls the speed of the simulation

    # --- End of Simulation ---
    print("\n--- Simulation Ended ---")
    final_value = bot.get_portfolio_value(market.market_price)
    profit_loss = final_value - bot.initial_capital
    print(f"BotZii's Initial Capital: {bot.initial_capital:.2f} Rs")
    print(f"BotZii's Final Portfolio Value: {final_value:.2f} Rs")
    print(f"Total Gain/Loss: {profit_loss:.2f} Rs")

    # Keep the window open for a bit to show the final state
    time.sleep(10)

    pygame.quit()

def draw_candlestick_chart(screen, history):
    chart_area = pygame.Rect(50, 80, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 300)
    pygame.draw.rect(screen, (20, 20, 40), chart_area)

    if not history:
        return

    max_price = max(h[1] for h in history) if history else 0
    min_price = min(h[2] for h in history) if history else 0
    price_range = max_price - min_price if max_price > min_price else 1

    candle_width = chart_area.width / (len(history) + 1) if len(history) > 0 else 10

    for i, (o, h, l, c) in enumerate(history):
        x = chart_area.left + i * candle_width

        # Determine color
        color = GREEN if c >= o else RED

        # Body
        body_start_y = chart_area.top + chart_area.height * (max_price - max(o, c)) / price_range
        body_end_y = chart_area.top + chart_area.height * (max_price - min(o, c)) / price_range
        body_height = body_end_y - body_start_y
        if body_height < 1: body_height = 1
        pygame.draw.rect(screen, color, (x, body_start_y, candle_width * 0.8, body_height))

        # Wick
        wick_start_y = chart_area.top + chart_area.height * (max_price - h) / price_range
        wick_end_y = chart_area.top + chart_area.height * (max_price - l) / price_range
        pygame.draw.line(screen, color, (x + candle_width * 0.4, wick_start_y), (x + candle_width * 0.4, wick_end_y), 1)

def draw_trader_info(screen, font, trader, current_price):
    info_area = pygame.Rect(0, SCREEN_HEIGHT - 180, SCREEN_WIDTH, 180)
    pygame.draw.rect(screen, (50, 50, 50), info_area)

    # Bot Name
    name_text = font.render(f"Trader: {trader.name}", True, WHITE)
    screen.blit(name_text, (20, SCREEN_HEIGHT - 160))

    # Cash
    cash_text = font.render(f"Cash: {trader.cash:.2f} Rs", True, WHITE)
    screen.blit(cash_text, (20, SCREEN_HEIGHT - 120))

    # Stocks Owned
    stocks_text = font.render(f"Stocks Owned: {trader.stocks_owned:.2f}", True, WHITE)
    screen.blit(stocks_text, (20, SCREEN_HEIGHT - 80))

    # Stock Value
    stock_value = trader.stocks_owned * current_price
    stock_value_text = font.render(f"Value in Stocks: {stock_value:.2f} Rs", True, WHITE)
    screen.blit(stock_value_text, (400, SCREEN_HEIGHT - 120))

    # Total Portfolio Value
    portfolio_value = trader.get_portfolio_value(current_price)
    portfolio_text = font.render(f"Total Portfolio: {portfolio_value:.2f} Rs", True, WHITE)
    screen.blit(portfolio_text, (400, SCREEN_HEIGHT - 80))


    # Profit / Loss
    profit_loss = portfolio_value - trader.initial_capital
    color = GREEN if profit_loss >= 0 else RED
    profit_text = font.render(f"P/L: {profit_loss:.2f} Rs", True, color)
    screen.blit(profit_text, (800, SCREEN_HEIGHT - 120))

    # Status
    status = "In Trade" if trader.in_trade else "Idle"
    status_text = font.render(f"Status: {status}", True, BLUE if trader.in_trade else WHITE)
    screen.blit(status_text, (800, SCREEN_HEIGHT - 80))


if __name__ == '__main__':
    main()
