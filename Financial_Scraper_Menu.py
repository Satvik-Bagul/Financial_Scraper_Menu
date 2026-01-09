import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt


def average_daily_return(data):
    data['Daily Return']= data['Close'].pct_change()                                  # .pct_change() calculates fractional change between elements in the DataFrame ((Current Element- Prior Element)/Prior Element. In our case: Daily Return= (Current closing price-Closing price of day before)/ Closing price of day before
    return data['Daily Return'].mean()*252

def volatility(data):
    return data['Daily Return'].std() * (252**0.5)                                    # Annualized volatility of a stock (measure of how much a stock's price fluctuates)       Functions used: .std gives standard deviation, multipled by square root of trading days (252 days= 1 trading year)

def latest_price(data):
    return data['Close'].iloc[-1]                                                      # [-1] as we need the last entry in the DataFrame to give us the latest price

def annualized_return(data):
    return (1+data['Daily Return']).prod()**(252/len(data))-1                          # .prod() returns the product of the values in the DataFrame. Here we are calculating the compounded annualized return of the stock

def Stock_Analyzer():
    print('---------------------------------')
    print('      Python Stock Analyzer')
    print('---------------------------------')

    
    try:
        ticker=input('Enter ticker of stock (eg: AAPL for Apple): ').upper()          # .upper() is used as yfinance takes ticker values only in uppercase as arguments

        if not ticker.isalpha():
            print('Error: Invalid Ticker')                                            # Checking if the ticker entered contains only alphabets (because stock tickers are only alphabets). if not, it raises a Value Error
            exit()
        
        print(f'\nDownloading the ticker data for a period of 1 year of {ticker}...')
        data=yf.Ticker(ticker).history(period='1y')                                   # 'data' is now a Pandas DataFrame that has collected the ticker data for a period of 1 year

        if data.empty:                                                                # data.empty is a function only present in the Pandas module, it checks if the given DataFrame is empty (if it is empty it returns 'True' else returns 'False')
            raise ValueError
            
        
        fh=f'{ticker}_prices.csv'                                                     # Creates a csv file of the data collected
        data.to_csv(fh)
        print(f'\nPrice History Saved to {fh}\n')

        while True:
            print('1. Average Daily Return')
            print('2. Volatility')
            print('3. Latest Price')
            print('4. Annualized Return')
            print('5. Graphical Analysis')
            print('6. Buy/Sell Signals')
            print('7. Full Analysis Report')
            print('8. Exit')
            print('-----------------------------')
            choice=input('Enter the number corresponding to the data you want to see: ')    # Taking input from user on what analysis they want to perform


            if choice=='1':
                avg_return=average_daily_return(data)
                print(f'Average Daily Return: {avg_return*100:.2f}%')                       # Multiplied by 100 to show percentage
                ch=input('Do you wish to perform another analysis? (yes/no): ')             # Taking input from user if they want to perform another analysis. If yes, the loop continues else it breaks.
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue


            elif choice=='2':
                vol=volatility(data)
                print(f'Volatility: {vol*100:.2f}%')
                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue


            elif choice=='3':
                price=latest_price(data)
                print(f'Latest Price: ${price:.2f}')
                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue


            elif choice=='4':
                ann_return=annualized_return(data)
                print(f'Annualized Return: {ann_return*100:.2f}%')
                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue


            elif choice=='5':
                data['MA50'] = data['Close'].rolling(50).mean()           # .rolling(num) means that a window of a specific size (num) will across the DataFrame, its a way to move through the data one step at a time to perform calculations on the data present in the window.
                d_MA50=data['MA50'].dropna()                              # .dropna() drops the rows where the DataFrame has no value so rows that have NaN, None or Null values are dropped
                data['MA200'] = data['Close'].rolling(200).mean()
                d_MA200=data['MA200'].dropna()

                data['Signal']=0
                data.loc[data['MA50'] > data['MA200'], 'Signal']=1          # .loc is used to access a group of rows and columns by labels or a boolean array. Here we are creating a new column 'Signal' in the DataFrame, where if the 50 day Moving Average is greater than the 200 day Moving Average, the value in the 'Signal' column will be 1
                data['Position']=data['Signal'].diff()                      # .diff() calculates the difference of a DataFrame element compared with another element in the DataFrame (default is the element in the previous row). Here we are creating a new column 'Position' in the DataFrame, where it calculates the difference between the current value in the 'Signal' column and the prior value in the 'Signal' column

                plt.figure(figsize=(12,6))                                   # This is the size of the graph to be generated
                plt.plot(data['Close'], label='Close Price')                 # This the data displayed on the graph that represents the closing price
                plt.plot(data['MA50'], label= '50 day MA')                   # This is also the data displayed on the graph but this time it is of the 50 day Moving Average
                plt.plot(data['MA200'], label='200 day MA')                  # This is also the data displayed on the graph but this time it is of the 200 day Moving Average 
                plt.plot(data[data['Position']==1].index,data['MA50'][data['Position']==1],'^',markersize=10,color='g',label='Buy Signal' )                                             # This is used to plot the buy and sell signals on the graph, here '^' represents an upward pointing triangle (buy signal) and 'v' represents a downward pointing triangle (sell signal)
                plt.plot(data[data['Position']==-1].index,data['MA50'][data['Position']==-1],'v', markersize=10, color='r', label='Sell Signal')                                        # markersize is used to specify the size of the marker on the graph                                              
                plt.title(f'{ticker} Price Chart with Moving Averages')      # This is the title of the graph, whatver is the argument in the function, is what is displayed as the title
                plt.xlabel('Date')                                           # This is the label of the x axis
                plt.ylabel('Price ($)')                                      # This is the label of the y axis
                plt.legend()                                                 # Because we have 3 streams of data displaye on the graph, we need to differentiate them, this is done with the help of plt.legend() (different colours for different data)
                plt.grid(True)                                               # This brings up a grid on the graph 

                plt.show()                                                   # This shows us the graph

                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue

            elif choice=='6':
                data['MA50'] = data['Close'].rolling(50).mean()           # .rolling(num) means that a window of a specific size (num) will across the DataFrame, its a way to move through the data one step at a time to perform calculations on the data present in the window.
                d_MA50=data['MA50'].dropna()                              # .dropna() drops the rows where the DataFrame has no value so rows that have NaN, None or Null values are dropped
                data['MA200'] = data['Close'].rolling(200).mean()
                d_MA200=data['MA200'].dropna()
                data['Signal']=0
                data.loc[data['MA50'] > data['MA200'], 'Signal']=1          # .loc is used to access a group of rows and columns by labels or a boolean array. Here we are creating a new column 'Signal' in the DataFrame, where if the 50 day Moving Average is greater than the 200 day Moving Average, the value in the 'Signal' column will be 1
                data['Position']=data['Signal'].diff() 
                if data['Position'].isnull().all():                          # Checks if all values in 'Position' column are empty. If it is, buy/sell sugnals cannot be generated.
                    print('No buy/sell signals generated based on the moving averages.')    
                
                buy_signals_pandas_format=list(data[data['Position']==1].index)            # this give us a list of all the dates where the 50 day MA is above the 200 day MA (a signal to buy the stock). Howver the dates are in pandas datetime format with date and tomezone and difficult to read, hence have to be converted to normal formats. We also stored these dates in a list
                buy_signals=[i.strftime('%Y-%m-%d') for i in buy_signals_pandas_format]                  # converting pandas datetime format to date format. strftime is used to convert datetime object to string format. Here we are converting it to 'Year-Month-Day' format
                print(f'Buy Signals on Dates:', end=' ')
                for i in sorted(buy_signals):
                    print(i, end=', ')
                print('\n')

                sell_signals_pandas_format=list(data[data['Position']==-1].index)          # Same thing done here except for sell signals (200 day ma is higher than 50 day ma)
                sell_signals=[i.strftime('%Y-%m-%d') for i in sell_signals_pandas_format]
                if sell_signals==[]:
                    print('No sell signals generated based on the moving averages.\n')
                else:
                    print(f'Sell Signals on Dates:', end=' ')
                    for i in sorted(sell_signals):
                        print(i, end=', ')
                    print('\n')
                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue


            elif choice=='7':
                D={}
              
                Average_Daily_Return=average_daily_return(data) 
                D['Average_Daily_Return']= Average_Daily_Return*100

                Volatility=volatility(data)
                D['Volatility']=Volatility*100

                Latest_Price=latest_price(data)
                D['Latest_Price']=Latest_Price 

                Annualized_Return=annualized_return(data)
                D['Annualized_Return']=Annualized_Return*100         

                data['MA50'] = data['Close'].rolling(50).mean()           # .rolling(num) means that a window of a specific size (num) will across the DataFrame, its a way to move through the data one step at a time to perform calculations on the data present in the window.
                d_MA50=data['MA50'].dropna()                              # .dropna() drops the rows where the DataFrame has no value so rows that have NaN, None or Null values are dropped
                data['MA200'] = data['Close'].rolling(200).mean()
                d_MA200=data['MA200'].dropna()

                data['Signal']=0
                data.loc[data['MA50'] > data['MA200'], 'Signal']=1          # .loc is used to access a group of rows and columns by labels or a boolean array. Here we are creating a new column 'Signal' in the DataFrame, where if the 50 day Moving Average is greater than the 200 day Moving Average, the value in the 'Signal' column will be 1
                data['Position']=data['Signal'].diff()                      # .diff() calculates the difference of a DataFrame element compared with another element in the DataFrame (default is the element in the previous row). Here we are creating a new column 'Position' in the DataFrame, where it calculates the difference between the current value in the 'Signal' column and the prior value in the 'Signal' column


                print('\n- - - - - - Analysis Summary - - - - - -\n')
                print(f'Latest Price: ${D["Latest_Price"]:.2f}')              # When .2f is written after the value to be printed in the {}, it specifies we need only the first 2 decimal places in the result
                print(f'Annualized returns: {D["Average_Daily_Return"]:.2f}%')
                print(f'Annualized returns (compounded): {D["Annualized_Return"]:.2f}%')
                print(f'Annualized volatility: {D["Volatility"]:.2f}%')       
                print(f'50 day Moving Average: {d_MA50.iloc[-1]:.3f}')   # .iloc is specific to Pandas library and used for indexing of data in the DataFrame. Here [-1] represents the latest data in the DataFrame
                print(f'200 day Moving Average: {d_MA200.iloc[-1]:.3f}')




                #Chart


                plt.figure(figsize=(12,6))                                   # This is the size of the graph to be generated
                plt.plot(data['Close'], label='Close Price')                 # This the data displayed on the graph that represents the closing price
                plt.plot(data['MA50'], label= '50 day MA')                   # This is also the data displayed on the graph but this time it is of the 50 day Moving Average
                plt.plot(data['MA200'], label='200 day MA')                  # This is also the data displayed on the graph but this time it is of the 200 day Moving Average 
                plt.plot(data[data['Position']==1].index,data['MA50'][data['Position']==1],'^',markersize=10,color='g',label='Buy Signal' )                                             # This is used to plot the buy and sell signals on the graph, here '^' represents an upward pointing triangle (buy signal) and 'v' represents a downward pointing triangle (sell signal)
                plt.plot(data[data['Position']==-1].index,data['MA50'][data['Position']==-1],'v', markersize=10, color='r', label='Sell Signal')                                        # markersize is used to specify the size of the marker on the graph                                              
                plt.title(f'{ticker} Price Chart with Moving Averages')      # This is the title of the graph, whatver is the argument in the function, is what is displayed as the title
                plt.xlabel('Date')                                           # This is the label of the x axis
                plt.ylabel('Price ($)')                                      # This is the label of the y axis
                plt.legend()                                                 # Because we have 3 streams of data displaye on the graph, we need to differentiate them, this is done with the help of plt.legend() (different colours for different data)
                plt.grid(True)                                               # This brings up a grid on the graph 

                plt.show()                                                   # This shows us the graph

                ch=input('Do you wish to perform another analysis? (yes/no): ')
                if ch.lower()!='yes':
                    print('Exiting the program.')
                    break
                else:
                    continue
            elif choice=='8':
                print('Exiting the program.')
                break
            else:
                print('Invalid choice! Please enter a valid option.\n')
                continue

         

        
       


    except ValueError as ve:                                         # Value Error is raised when data.empty() is True, so if an input isn't alphabet, this error is raised and handled
        print(f'Error: No such data exists or Invalid Ticker')
        exit()

    except Exception as e:                                           # This block of code to make sure any uncaught exceptions are handled.
        print(f'Error downloading data: Invalid ticker or no such data exists')
        print(e)
        exit()
    

Stock_Analyzer()