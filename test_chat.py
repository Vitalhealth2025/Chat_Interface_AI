from chat_interface import AIChat
chat = AIChat()

# Load your business documents
chat.load_document("quarterly_report.pdf")
chat.load_document("customer_data.csv")
chat.load_document("meeting_notes.txt")

# Now ask questions about your documents!
response = chat.chat("What are the key insights from Q1?")
print("Response:", response)