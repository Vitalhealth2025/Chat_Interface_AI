#!/usr/bin/env python3
"""Test improved text formatting for documents"""

from utils import clean_text, format_for_display

print("=" * 70)
print("TESTING IMPROVED TEXT FORMATTING")
print("=" * 70)

# Test 1: Sample document with irregular formatting
sample_doc = """
Product Price List

Item Name        Price    Quantity
Apple            $1.50    100
Banana           $0.75    150
Orange           $2.00    80

SPECIAL OFFERS
Buy 2 get 1 free on apples
Banana bundle discount available



Notes and important information:
- All prices are in USD
- Delivery available in 5-7 business days
"""

print("\n1. BEFORE formatting (raw text):")
print("-" * 70)
print(repr(sample_doc[:150]))

print("\n2. AFTER clean_text:")
print("-" * 70)
cleaned = clean_text(sample_doc)
print(cleaned)

print("\n3. AFTER format_for_display (with filename):")
print("-" * 70)
formatted = format_for_display(cleaned, "Price_List.txt")
print(formatted)

print("\n" + "=" * 70)

# Test 2: Extract with headers
print("\nTest 2: Content with headers")
print("-" * 70)

doc_with_headers = """HEALTH FAIR PRICE LIST

GENERAL INFORMATION
Opening hours: 9 AM to 5 PM
Contact: 555-1234

PRICE SCHEDULE
Service A: $50
Service B: $75
Service C: $100

SCANNER PRICING
Standard scan: $30
Premium scan: $50
Emergency scan: $75"""

cleaned2 = clean_text(doc_with_headers)
formatted2 = format_for_display(cleaned2, "Health_Fair_Scanner_Price.txt")
print(formatted2)

print("\n" + "=" * 70)
print("FORMATTING TEST COMPLETE")
print("=" * 70)
