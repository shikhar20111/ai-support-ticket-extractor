import instructor
from openai import OpenAI
from pydantic import BaseModel,Field,EmailStr
from typing import Optional,Literal
import json


#The RULES (OUR TARGET BLUEPRINT)

class CustomerContact(BaseModel):
    name:str = Field(description="The first and last name of the customer")
    email:EmailStr = Field(description="The customers email address")



class SupportTicket(BaseModel):
    customer_details: CustomerContact
    # summary:str = Field(description="A short,1-sentence summary of the problem")
    summary: str = Field(
    description=(
        """Write exactly one concise sentence describing the customer's 
        main problem and requested resolution. Include important details 
        such as damaged or missing items when relevant."""
    )
)
    urgency:Literal["High","Medium","Low"] = Field(description="Must be either: High, Medium or Low")
    # order_number: Optional[str] = Field(default=None,description="The Order ID is available like #12345")
    order_number: Optional[str] = Field(
    default=None,
    description=(
        """Extract the customer's order number if present. 
        Order numbers may contain letters, numbers, hyphens, or a # prefix. 
        For example: #12345, #QC-78421, QC-78421. 
        If multiple formats of the same order number appear, return the most complete format. 
        Return null only if no order number is present."""
    )
)


# the messy unstructured data
# messy_email=""" 
# From: Sarah Jenkins (sarah.j@myemail.com)
# subject: Help! My order #99812 arrived broken!


# Hi support team, I opened my delivery box today and the ceramic mug I ordered is completely smashedinto pieces.
# This was supposed to be a birthday gift for this weekend. Please send a replacement right away!
# """


messy_email=""" 

From: Priya Malhotra <priya.malhotra92@gmail.com>
To: support@quickcart.com
Subject: Re: Order issue / partial delivery / damaged item / PLEASE HELP!!!

Hi Team,

I'm honestly not sure who I should contact about this, so I'm sending this to support.

I placed an order sometime last week, I think it was on Tuesday or Wednesday, using my account under the name Priya Malhotra. The order confirmation says #QC-78421, although another email I received seems to mention 78421 without the QC prefix, so I'm not sure which one you need.

The package finally arrived yesterday evening, but there are multiple problems.

First, the blue ceramic dinner set I ordered arrived with two plates completely cracked and one bowl broken. The outer box was also badly damaged when it arrived. I took some pictures immediately after opening it if those are required.

Second, I ordered a set of six glasses as part of the same order, but I only received four. I checked the packaging twice and there definitely aren't any more inside.

The strange thing is that the tracking page says "Delivered - Complete" even though I'm clearly missing two glasses. The delivery person also mentioned that one of the smaller packages might arrive separately, but it's already been more than 24 hours and there is still nothing.

I originally bought the dinner set because my parents are visiting this Saturday and we are hosting a small dinner. Today is Thursday, so I really need the damaged plates and missing glasses sorted out before Saturday if possible.

I don't necessarily need a refund. If you can send replacement plates and the two missing glasses quickly, that would actually be much better. If replacement isn't possible, then please let me know what my refund options are.

Also, I noticed that my account profile has my old email address listed as priyamalhotra@gmail.com, but the order confirmation was sent to priya.malhotra92@gmail.com. Please use the latter one for this issue.

For reference, my phone number ends in 4821, although I would prefer not to put my full number in an email.

Please don't make me place another order for these items because the prices are higher now than when I originally bought them.

I've already tried the chatbot twice and it kept telling me the order was successfully delivered, which is why I'm contacting a human this time.

Thanks,
Priya

P.S. The order was paid using UPI, not a credit card. I'm mentioning this in case you need it for the refund process.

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