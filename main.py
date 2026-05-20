import sqlite3
import os
from colorama import Fore, Style, init

init(autoreset=True)

# setup sqlite3
connection = sqlite3.connect("database.db")
cursor = connection.cursor()

def isnumber(num):
    try:
        float(num)
        return True
    except ValueError:
        return False
def isyn(text):
    if text.lower() == "y":
        return True
    elif text.lower() == "n":
        return True
    else: return False

    
def clearterm():
    os.system('cls' if os.name == 'nt' else 'clear')

def setup():
    cursor.execute("CREATE TABLE IF NOT EXISTS category (name TEXT, amount INTEGER, value INTEGER, carry TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS purchases (name TEXT, category TEXT, spent INTEGER)")
    cursor.execute("CREATE TABLE IF NOT EXISTS archive (name TEXT, category TEXT, spent INTEGER, month INTEGER)")
    connection.commit()

    print("Welcome to setup. First we will set your categories.")
    while True:
        category = input("What is the name of your category (enter 'esc' to skip or 'exit' to exit)\n")
        
        if category.lower() == "esc":
            break
        elif category.lower() == "exit":
            exit()
        elif category.lower() == "":
            print(f"{Fore.RED}Invalid option, restarting setup{Style.RESET_ALL}")
            continue


        amount = input(f"What is the maximium amount you want to spend for {Fore.CYAN}{category}{Style.RESET_ALL}\n$")
        if isnumber(amount) == False:
            print(f"{Fore.RED}Not a number, restarting setup{Style.RESET_ALL}")
            continue
        else:
            carry = input(f"Should this category carry over to the next month? (y/n)\n")
            if isyn(carry) == False:
                print(f"{Fore.RED}Invalid option, repeating setup.{Style.RESET_ALL}")
            else:
                cursor.execute(f'INSERT INTO category VALUES ("{category.lower()}", "{amount.lower()}", "{amount.lower()}", "{carry.lower()}")')
                connection.commit()

                cont = input("Do you need to add another category? (y/N)\n")
                if cont == "y":
                    continue
                else: break

def main():
    print("The program is now in normal mode. Here you can view you balances, and record purchases")
    while True:
        cmd = input("What do you want to do (list for list of commands)\n>")
        if cmd.lower() == "view":
            cursor.execute("SELECT name, value FROM category")
            rows = cursor.fetchall()
            for name, value in rows:
                print(f"{name}: ${value}")

        elif cmd.lower() == "record":
            name = input("What is the name of the purchase\n")
            category = input("What category is the purchase for\n")

            #Check if category is real
            cursor.execute("SELECT name FROM category")
            names = [row[0] for row in cursor.fetchall()]
            if category.lower() not in names:
                print(f"{Fore.RED}Invalid category{Style.RESET_ALL}")
            else:
                cost = input("What is the cost of the purchase\n$")
                if isnumber(cost) == True:
                    #Update value in db
                    cursor.execute(f"SELECT value FROM category WHERE name = '{category.lower()}'")
                    output = cursor.fetchall()
                    current = output[0][0]
                    new = current - float(cost)
                    cursor.execute(f'UPDATE category SET value = {new} WHERE name = "{category.lower()}"')

                    # Write purchases to the purrchases table
                    cursor.execute(f'INSERT INTO purchases VALUES ("{name.lower()}", "{category.lower()}", "{cost}")')
                    connection.commit()
                else:
                    print(f"{Fore.RED}Not a number{Style.RESET_ALL}")
        
        elif cmd.lower() == "viewp":
            cursor.execute("SELECT * FROM purchases ORDER BY category, name")
            rows = cursor.fetchall()
            current_category = None
            for name, category, price in rows:
                if category != current_category:
                    current_category = category
                    print(f"\n=== {Fore.CYAN}{category}{Style.RESET_ALL} ===")

                print(f"{name:20} {Fore.RED}${price:8.2f}{Style.RESET_ALL}")

        elif cmd.lower() == "viewa":
            cursor.execute("SELECT * FROM archive ORDER BY month, category, name")
            rows = cursor.fetchall()
            print("Viewing ARCHIVED purchases")

            currentMonth = None
            currentCategory = None

            for name, category, price, month in rows:
                if month != currentMonth:
                    currentMonth = month
                    currentCategory = None
                    print(f"\n\n===== MONTH {Fore.YELLOW}{month}{Style.RESET_ALL} =====")

                if category != currentCategory:
                    currentCategory = category
                    print(f"\n=== {Fore.CYAN}{category}{Style.RESET_ALL} ===")

                print(f"{name:20} {Fore.RED}${price:8.2f}{Style.RESET_ALL}")

        elif cmd.lower() == "debug":
            confirm = input(f"{Fore.RED}WARNING: You are entering dangerous territory! Commands entered here CAN NOT be reverted. Type 'Yes, do as I say!' to continue{Style.RESET_ALL}\n")
            if confirm == "Yes, do as I say!":
                cmd = input("Enter your SQL query/command\n>")
                cursor.execute(cmd)
                connection.commit()
                if "SELECT" in cmd:
                    print(cursor.fetchall())
            else: print("Did not confirm, exiting")

        elif cmd.lower() == "setup":
            setup()

        elif cmd.lower() == "newmonth":
            newmonth()

        elif cmd.lower() == "clear":
            clearterm()

        elif cmd.lower() == "exit":
            exit()

        elif cmd.lower() == "list":
            print("view: view balances for your categories\nrecord: Record a purchase\nviewp: View purchases\nviewa: View archived purchases (from previous months)\nsetup: Run the setup program\nnewmonth: run the new month process\ndebug: manually edit the database\nclear: clear the terminal\nlist: Display this message\nexit: Cleanly exit the program")
    
        elif cmd.lower() == "":
            continue

        else: print("Command not found. Try again")

def newmonth():
    cursor.execute("SELECT COUNT(*) FROM archive")
    count = cursor.fetchall()
    print(count[0][0])
    if count[0][0] == 0:
        month = 1
    else:
        cursor.execute("SELECT month FROM ARCHIVE")
        months = cursor.fetchall()
        largest = max(months)
        print(largest)
        month = largest[0] + 1

    print("Its a new month. Categories will now reset or carry over.")
    cursor.execute("SELECT * FROM category")
    row = cursor.fetchall()
    for name, amount, value, carry in row:
        if carry == "n":
            cursor.execute(f'UPDATE category SET value = {amount} WHERE name = "{name}"')
        elif carry == "y":
            cursor.execute(f'UPDATE category SET value = {value + amount} WHERE name = "{name}"')

    # Archive current purchases

    cursor.execute("SELECT * FROM purchases")
    row = cursor.fetchall()
    for name, category, spent in row:
        cursor.execute(f'INSERT INTO archive VALUES ("{name}", "{category}", "{spent}", {month})')

    cursor.execute("DELETE FROM purchases")
    connection.commit()

setup()
main()
