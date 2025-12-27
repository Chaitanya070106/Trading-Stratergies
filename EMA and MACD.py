import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import timedelta,datetime,date
## Getting data from y finance:

def getYfinance(ticker,start_date,end_date,):
    format_date="%Y-%m-%d"

    date=datetime.strptime(end_date,format_date)#convert from string type to date type
    date=date+timedelta(days=1)                 #Add one day
    end_date=date.strftime(format_date)         #converts to string type date

    df=yf.download(ticker,start_date,end_date)
    return df
today = date.today().isoformat()
stock_data=getYfinance("RELIANCE.NS","2025-01-01",today)
stock_data



#NOW Finding EMA 12, 128, 200
stock_data['EMA12']=stock_data['Close'].ewm(span=12,min_periods=0,adjust=False).mean()
# span tells us the weighting given to the new data, adjusted=false implies that pandas uses a recersive funtion rather than carrying out the exact calculations
stock_data["EMA128"]=stock_data["Close"].ewm(span=128,min_periods=0,adjust=False).mean()
stock_data["EMA200"]=stock_data["Close"].ewm(span=200,min_periods=0,adjust=False).mean()

# for the volume when the volume falls below the moving avarage it shows reduced intrest if the public.

#NOW Finding EMA 12, 128, 200
stock_data['EMA12_V']=stock_data['Volume'].ewm(span=12,min_periods=0,adjust=False).mean()
# span tells us the weighting given to the new data, adjusted=false implies that pandas uses a recersive funtion rather than carrying out the exact calculations
stock_data["EMA128_V"]=stock_data["Volume"].ewm(span=128,min_periods=0,adjust=False).mean()
stock_data["EMA200_V"]=stock_data["Volume"].ewm(span=200,min_periods=0,adjust=False).mean()

stock_data["EMA26"]=stock_data["Close"].ewm(span=26,min_periods=0,adjust=False).mean()
stock_data["MACD"]=stock_data["EMA12"]-stock_data["EMA26"]
stock_data["MACD_signal"]=stock_data["MACD"].ewm(span=9,min_periods=0,adjust=False).mean()


found = False
channel_width = 0.1
number_of_entries = len(stock_data)
indicator="EMA12"
while not found:
    count_initial = 0                       # reset each iteration
    for i in range(number_of_entries):
        ema = int(stock_data[indicator].iloc[i])
        close = int(stock_data["Close"].iloc[i])
        upper = ema + channel_width
        lower = ema  - channel_width

        if lower <= close and close <= upper:
            count_initial += 1

    if (count_initial / number_of_entries) >= 0.65:
        found = True
    else:
        channel_width += 0.1

stock_data["channel_high"]=stock_data["EMA12"]+channel_width
stock_data["channel_low"]=stock_data["EMA12"]-channel_width


stock_data["Buy_signal"] = 0
stock_data["Sell_signal"] = 0
stock_data["gradient"] = 0
stock_data["Buy_signal_EMA12"] = 0
stock_data["Sell_signal_EMA12"] = 0
stock_data["Buy_signal_MACD"] = 0
stock_data["Sell_signal_MACD"] = 0

for i in range(1, len(stock_data)-1):
    gradient=stock_data["EMA12"].iloc[i+1]-stock_data["EMA12"].iloc[i]
    stock_data.iloc[i, stock_data.columns.get_loc("gradient")] = gradient
for i in range(1,len(stock_data)-1):
    if( stock_data["gradient"][i] > 0 and stock_data["gradient"][i-1] < 0):
        stock_data.iloc[i, stock_data.columns.get_loc("Buy_signal_EMA12")] = 1
    elif (stock_data["gradient"][i] < 0 and stock_data["gradient"][i-1] > 0):
        stock_data.iloc[i, stock_data.columns.get_loc("Sell_signal_EMA12")] = 1

    # from MACD indicator
    if(stock_data["MACD_signal"][i] > stock_data["MACD"][i]):
        stock_data.iloc[i, stock_data.columns.get_loc("Buy_signal_MACD")] = 1
    elif(stock_data["MACD_signal"][i] < stock_data["MACD"][i]):
        stock_data.iloc[i, stock_data.columns.get_loc("Sell_signal_MACD")] = 1
        
stock_data["Buy_signal"]=stock_data["Buy_signal_MACD"] & stock_data["Buy_signal_EMA12"]
stock_data["Sell_signal"]=stock_data["Sell_signal_MACD"] & stock_data["Sell_signal_EMA12"]

plt.figure(figsize=(20,8))

# Plot Close and EMAs and Channel

plt.plot(stock_data.index.to_numpy(), stock_data["Close"].to_numpy(), label="Close price", color="black")
plt.plot(stock_data.index.to_numpy(), stock_data["EMA12"].to_numpy().ravel(), label="EMA 12", color="blue")
#plt.plot(stock_data.index.to_numpy(), stock_data["EMA128"].to_numpy().ravel(), label="EMA 128", color="red")
#plt.plot(stock_data.index.to_numpy(), stock_data["EMA200"].to_numpy().ravel(), label="EMA 200", color="green")

#plt.plot(stock_data.index.to_numpy(), stock_data["channel_high"].to_numpy().ravel(), label="EMA 200", color="green")
#plt.plot(stock_data.index.to_numpy(), stock_data["channel_low"].to_numpy().ravel(), label="EMA 200", color="red")


buy_signal = stock_data[stock_data["Buy_signal"] == 1]
plt.scatter(buy_signal.index.to_numpy(), buy_signal["Close"].to_numpy().ravel(), marker="^", color="green", label="Buy_Signal", s=50)

sell_signal = stock_data[stock_data["Sell_signal"] == 1]
plt.scatter(sell_signal.index.to_numpy(), sell_signal["Close"].to_numpy().ravel(), marker="v", color="red", label="Sell_Signal", s=50)


plt.title("Price with EMA and Trading Signals")
plt.xlabel("Date")
plt.ylabel("Price")
plt.legend()
plt.show()

plt.figure(figsize=(20,8))
plt.plot(stock_data.index.to_numpy(), stock_data["MACD"].to_numpy().ravel(), label="MACD", color="red")
plt.plot(stock_data.index.to_numpy(), stock_data["MACD_signal"].to_numpy().ravel(), label="Siganl", color="green")
plt.title("MACD indicator")
plt.xlabel("Date")
plt.ylabel("Value")
plt.legend()
buy_signal = stock_data[stock_data["Buy_signal"] == 1]
plt.scatter(buy_signal.index.to_numpy(), buy_signal["MACD"].to_numpy().ravel(), marker="^", color="green", label="Buy_Signal", s=50)

sell_signal = stock_data[stock_data["Sell_signal"] == 1]
plt.scatter(sell_signal.index.to_numpy(), sell_signal["MACD"].to_numpy().ravel(), marker="v", color="red", label="Sell_Signal", s=50)
plt.legend()
plt.show()


plt.figure(figsize=(20,8))
plt.plot(stock_data.index.to_numpy(), stock_data["EMA12_V"].to_numpy().ravel(), label="Volume Ema", color="red")
plt.plot(stock_data.index.to_numpy(), stock_data["Volume"].to_numpy().ravel(), label="Volume", color="black")
plt.title("Volume with moving average")
plt.xlabel("Date")
plt.ylabel("Volume")
plt.legend()
plt.show()

# Initialize variables
initial_capital = 100000
capital = initial_capital
position = 0

# Buy-and-hold shares - FIXED: Use iloc[0] not iloc[1]
first_close_price = float(stock_data["Close"].iloc[0])  # DAY 0 price
bought_and_held_shares = initial_capital / first_close_price

# Simulate trading
for i in range(len(stock_data)):
    # Get current price as scalar
    price = float(stock_data["Close"].iloc[i])
    
    # Check for buy signal
    if stock_data["Buy_signal"].iloc[i] == 1:
        shares_to_buy = capital // price  # Integer division for whole shares
        if shares_to_buy > 0:
            position += shares_to_buy
            capital -= shares_to_buy * price + position * price*0.005
            
    
    # Check for sell signal  
    elif stock_data["Sell_signal"].iloc[i] == -1 and position > 0:
        capital += position * price - position * price*0.005
        position = 0

# Final values
last_close_price = float(stock_data["Close"].iloc[-1])
Algo_value = capital + position * last_close_price
bought_held_value = bought_and_held_shares * last_close_price

# Calculate returns
Algo_percentage = (Algo_value - initial_capital) / initial_capital
bought_held_percent = (bought_held_value - initial_capital) / initial_capital

# Print results
print("="*50)
print(f"INITIAL CAPITAL: ${initial_capital:,.2f}")
print("="*50)
print(f"ALGORITHM STRATEGY:")
print(f"  Final Value:    ${Algo_value:,.2f}")
print(f"  Total Return:   {Algo_percentage*100:+.2f}%")
print(f"  Profit/Loss:    ${Algo_value - initial_capital:+,.2f}")
print()
print(f"BUY & HOLD STRATEGY:")
print(f"  Final Value:    ${bought_held_value:,.2f}")
print(f"  Total Return:   {bought_held_percent*100:+.2f}%")
print(f"  Profit/Loss:    ${bought_held_value - initial_capital:+,.2f}")
print()
print("="*50)
print(f"COMPARISON:")
print(f"  Algorithm vs Buy & Hold: ${Algo_value - bought_held_value:+,.2f}")
print(f"  Relative Difference:     {Algo_percentage*100 - bought_held_percent*100:+.2f}%")
print("="*50)
