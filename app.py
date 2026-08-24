import instructor
from openai import OpenAI
from pydantic import BaseModel,Field,EmailStr
from typing import Optional
import json


#The RULES (OUR TARGET BLUEPRINT)

class CustomerContact(BaseModel):
    name:str = Field(description="The first and last name of the customer")
    email:EmailStr = Field(description="The customers email address")



class SupportTicket(BaseModel):
    customer_details: CustomerContact
    summary:str = Field(description="A short,1-sentence summary of the problem")
    urgency:str = Field(description="Must be either: High, Medium or Low")
    order_number: Optional[str] = Field(default=None,description="The Order ID is available like #12345")


# the messy unstructured data
messy_email=""" 
From: Sarah Jenkins (sarah.j@myemail.com)
subject: Help! My order #99812 arrived broken!


Hi support team, I opened my delivery box today and the ceramic mug I ordered is completely smashedinto pieces.
This was supposed to be a birthday gift for this weekend. Please send a replacement right away!
"""

#section3 THE ENGINE PROCESSING DATA

def extract_clean_data(raw_text):
    client=instructor.from_openai(
        OpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama",
        ),
        mode=instructor.Mode.JSON
        )


    print("AI is reading the text and organizing it...")

    clean_result= client.chat.completions.create(
        model="llama3.2",
        response_model=SupportTicket,
        messages=[
            {"role":"user","content":f"Extract information from this text:\n\n{raw_text}"}
        ],
    )

    return clean_result


if __name__=="__main__":
    try:
        output=extract_clean_data(messy_email)

        print("\n success! here is your perfectly cleaned data:")
        print(output.model_dump_json(indent=4))

        filename="processed_tickets.json"

        data_to_save=output.model_dump()

        with open(filename,"w",encoding="utf-8") as file:
            json.dump(data_to_save, file, indent=4)


        print(f"Data successfully saved locally to: {filename}")

    except Exception as error:
        print(f"\n something went wrong:{error}")