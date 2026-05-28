"""
Purpose:
    EMI calculator tool for loan-advisory questions.

Flow:
    Query -> parse loan numbers -> calculate EMI -> return structured result.

OOP note:
    EMICalculator is a class because parsing and calculation are related tool
    behavior. Methods keep each step understandable for beginner Python readers.
"""

import re
from typing import Dict, Optional


class EMICalculator:
    """Calculates illustrative Equated Monthly Instalment values."""

    def _extract_amount(self, query: str) -> Optional[float]:
        """Find the loan amount in the user's query."""

        # Match Indian phrasing like "25 lakh" or "25 lac".
        lakh_match = re.search(r"(\d+(?:\.\d+)?)\s*(lakh|lac)", query, re.I)
        if lakh_match:
            return float(lakh_match.group(1)) * 100000

        # Fallback: match a large number like 2500000 or INR 2500000.
        amount_match = re.search(r"(?:rs\.?|inr|₹)?\s*(\d{5,})", query, re.I)
        return float(amount_match.group(1)) if amount_match else None

    def _extract_rate(self, query: str) -> Optional[float]:
        """Find annual interest rate, for example 8.5%."""

        rate_match = re.search(r"(\d+(?:\.\d+)?)\s*%", query)
        return float(rate_match.group(1)) if rate_match else None

    def _extract_years(self, query: str) -> Optional[int]:
        """Find tenure in years or convert months to years."""

        years_match = re.search(r"(\d+)\s*(year|years|yr|yrs)", query, re.I)
        months_match = re.search(r"(\d+)\s*(month|months)", query, re.I)
        if years_match:
            return int(years_match.group(1))
        if months_match:
            return max(1, int(months_match.group(1)) // 12)
        return None

    def run(self, query: str) -> Dict[str, object]:
        """Parse query values and calculate EMI.

        This method returns a dictionary because dictionaries are easy to convert
        to JSON and easy to show in the Streamlit trace panel.
        """

        principal = self._extract_amount(query)
        annual_rate = self._extract_rate(query)
        years = self._extract_years(query)

        # Validate required inputs before doing math.
        missing = []
        if principal is None:
            missing.append("loan amount")
        if annual_rate is None:
            missing.append("annual interest rate")
        if years is None:
            missing.append("tenure")
        if missing:
            return {"ok": False, "missing": missing, "message": "Please provide " + ", ".join(missing) + "."}

        # EMI formula:
        # EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        # P = principal, r = monthly interest rate, n = number of months.
        monthly_rate = annual_rate / (12 * 100)
        months = years * 12
        emi = principal * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1)
        total_payment = emi * months

        # Round values for clean display.
        return {
            "ok": True,
            "principal": round(principal, 2),
            "annual_rate": annual_rate,
            "years": years,
            "monthly_emi": round(emi, 2),
            "total_payment": round(total_payment, 2),
            "total_interest": round(total_payment - principal, 2),
        }
