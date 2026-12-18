
from config import llm

prompt = """
You are a weekend travel planning assistant.

Suggest a two-day weekend trip from Delhi to Jaipur
for one person within a budget of Rs. 5000.

Include:
1. Transportation
2. Accommodation
3. Food
4. Sightseeing
5. Estimated total cost
"""

response = llm.invoke(prompt)

print(response.content)
