print("==============================")
print("       PYTHON CALCULATOR.    ")
print("==============================")

while True:
    print("\n Select an Opertation ")
    print("1.   Addition (+)")
    print("2.   Subtraction. (-)")
    print("3.   Multiplacation (*)")
    print("4.   Division (/)")
    print("5.   Modulus (%)")
    print("6.   Power (**)")
    print("7.   Exit ")

    choice = input("\n Enter your Choice (1-7): ")

    if choice == "7":
        print("Thank you for using Python Calculator! ")
        break
    if choice not in ["1", "2", "3", "4" "5", "6"]:
        print("Invalid choice. Please try again. ")
        continue
    try:
        num1 = float(input("Enter first number: "))
        num2 = float(input("Enter Second Number: "))
        if choice == "1":
            result = num1 + num2
            print("Result: ", result)
        elif choice == "2":
            result = num1 - num2
            print("Result:", result)
        elif choice == "3":
            result = num1 * num2
            print("Result: ", result)
        elif choice == "4":
            if num2 == 0:
                print("Error: Cannot divide by zero. ")
            else:
                result = num1 / num2
                print("Result: ", result)

        elif choice == "5":
            result = num1 % num2 
            print("Result: ", result)
        elif choice == "6":
            result = num1 ** num2
            print("Result: ", result)
    except ValueError:
        print("Invalid input: Please enter numeric values: ")