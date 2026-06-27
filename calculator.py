import config

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import calendar

from num2words import num2words



def indian_format(number):
    number = float(number)

    if number.is_integer():
        number = int(number)
        decimal = ""
    else:
        decimal = f"{number:.2f}".split(".")[1]
        number = int(number)

    s = str(number)

    if len(s) <= 3:
        result = s
    else:
        result = s[-3:]
        s = s[:-3]

        while len(s) > 2:
            result = s[-2:] + "," + result
            s = s[:-2]

        if s:
            result = s + "," + result

    if decimal:
        result += "." + decimal

    return result



def calculate(data):

    # Convert input values
    loan_amount = float(data.get("loan_amount", 0))
    total_loans = float(data.get("total_loans", 0))
    total_gold_loans = float(data.get("total_gold_loans", 0))
    existing_exposure = float(data.get("existing_exposure", 0))
    avg_ltv = float(data.get("avg_ltv", 0))
    net_weight = float(data.get("net_weight", 0))
    pglr = float(data.get("pglr", 0))

    # Loan Term
    loan_term = int(data["loan_term"])

    # Fixed Values
    data["max_ltv"] = config.MAX_LTV
    data["roi"] = config.ROI
    data["gro"] = config.GRO

    # Loan Margin
    data["loan_margin"] = (
        config.MAX_TOTAL_LOANS - total_loans
    )

    # Gold Loan Margin
    data["gold_loan_margin"] = (
        config.MAX_TOTAL_GOLD_LOANS - total_gold_loans
    )

    # Eligible Loan Amount
    data["eligible_amount"] = (
        pglr * net_weight
    )

    # New Exposure
    data["new_exposure"] = (
        existing_exposure + data["eligible_amount"]
    )

    # Present LTV
    if data["eligible_amount"] > 0:
        data["ltv_present"] = round(
            (
                loan_amount / data["eligible_amount"]
            ) * 100,
            2
        )
    else:
        data["ltv_present"] = 0



    # New Average LTV
    data["new_avg_ltv"] = round(
        (
            avg_ltv + data["ltv_present"]
        ) / 2,
        2
    )



    # Loan Date
    loan_date = datetime.strptime(
        data["date"],
        "%Y-%m-%d"
    )

    data["date"] = loan_date.strftime("%d-%m-%Y")

    data["day"] = loan_date.day
    data["month"] = calendar.month_name[
        loan_date.month
    ]
    data["year"] = loan_date.year

    expiry_date = (
        loan_date
        + relativedelta(months=loan_term)
        - timedelta(days=1)
    )

    data["loan_expiry"] = expiry_date.strftime(
        "%d-%m-%Y"
    )

    # Account Maintenance
    if loan_amount < 50000:
        data["acc_maintenance"] = (
            config.ACCOUNT_MAINTENANCE_BELOW_50000
        )
    else:
        data["acc_maintenance"] = (
            config.ACCOUNT_MAINTENANCE_50000_AND_ABOVE
        )

    # Appraiser Charges
    appraiser = (
        loan_amount
        * config.APPRAISER_PERCENT
    ) / 100

    data["apprsr_chrgs"] = min(
        appraiser,
        config.APPRAISER_MAX
    )

    # Second Appraiser
    if loan_amount > config.SECOND_APPRAISER_LIMIT:
        data["second_appraiser"] = (
            config.SECOND_APPRAISER_CHARGE
        )
    else:
        data["second_appraiser"] = 0

    # Total Charges (For APR)
    if loan_amount < 50000:
        other_charges = (
            config.TOTAL_CHARGES_BELOW_50000
        )
    else:
        other_charges = (
            config.TOTAL_CHARGES_50000_AND_ABOVE
        )

    data["total_charges"] = (
        data["apprsr_chrgs"]
        + data["second_appraiser"]
        + other_charges
    )

    # Interest (Simple Interest)
    interest = round(
        (
            loan_amount
            * config.ROI
            * (loan_term / 12)
        ) / 100,
        2
    )

    data["interest"] = interest

    # Total Amount Payable
    data["total_amount"] = round(
        loan_amount + interest,
        2
    )

    # APR
    total_cost = (
        interest
        + data["total_charges"]
    )

    data["apr"] = round(
        (
            total_cost
            / loan_amount
        )
        * (12 / loan_term)
        * 100,
        2
    )

    # Loan Amount in Words
    data["loan_amount_in_words"] = (
        num2words(
            int(loan_amount),
            lang="en_IN"
        ).title()
        + " Only"
    )




  
    # Number Formatting

    data["loan_amount"] = indian_format(loan_amount)

    data["total_loans"] = indian_format(total_loans)
    data["total_gold_loans"] = indian_format(total_gold_loans)

    data["loan_margin"] = indian_format(data["loan_margin"])
    data["gold_loan_margin"] = indian_format(data["gold_loan_margin"])

    data["eligible_amount"] = indian_format(data["eligible_amount"])

    data["existing_exposure"] = indian_format(existing_exposure)
    data["new_exposure"] = indian_format(data["new_exposure"])

    data["collateral_value"] = indian_format(data["collateral_value"])

    data["interest"] = indian_format(interest)
    data["total_amount"] = indian_format(data["total_amount"])

    return data