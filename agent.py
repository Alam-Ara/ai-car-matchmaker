import mysql.connector
from datetime import datetime
import json
import os
import sys
import argparse
import re
import random
from search_tool import search_cars

# Database credentials
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "1234",
    "database": "car_matchmaker"
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def load_session(session_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM session_states WHERE session_id = %s", (session_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if row:
        # Parse history
        history = []
        if row['conversation_history']:
            try:
                history = json.loads(row['conversation_history'])
            except:
                pass
        
        target_date_str = None
        if row['target_date']:
            target_date_str = row['target_date'].strftime('%Y-%m-%d')
            
        return {
            "session_id": row['session_id'],
            "intent": row['intent'],
            "budget": row['budget'],
            "car_type": row['car_type'],
            "target_date": target_date_str,
            "selected_car_id": row['selected_car_id'],
            "customer_name": row['customer_name'],
            "customer_email": row['customer_email'],
            "customer_license": row['customer_license'],
            "checkout_step": row['checkout_step'] or 'none',
            "history": history
        }
    else:
        # Create default session state
        return {
            "session_id": session_id,
            "intent": None,
            "budget": None,
            "car_type": None,
            "target_date": None,
            "selected_car_id": None,
            "customer_name": None,
            "customer_email": None,
            "customer_license": None,
            "checkout_step": 'none',
            "history": []
        }

def save_session(session_id, slots, history):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if session exists
    cursor.execute("SELECT 1 FROM session_states WHERE session_id = %s", (session_id,))
    exists = cursor.fetchone()
    
    intent = slots.get('intent')
    budget = slots.get('budget')
    car_type = slots.get('car_type')
    target_date = slots.get('target_date')
    selected_car_id = slots.get('selected_car_id')
    customer_name = slots.get('customer_name')
    customer_email = slots.get('customer_email')
    customer_license = slots.get('customer_license')
    checkout_step = slots.get('checkout_step', 'none')
    history_json = json.dumps(history)
    
    # Convert empty/null values
    if budget == '': budget = None
    if target_date == '' or target_date == 'None': target_date = None
    if selected_car_id == '': selected_car_id = None
    
    if exists:
        query = """
            UPDATE session_states 
            SET intent = %s, budget = %s, car_type = %s, target_date = %s, 
                selected_car_id = %s, customer_name = %s, customer_email = %s, 
                customer_license = %s, checkout_step = %s, conversation_history = %s
            WHERE session_id = %s
        """
        cursor.execute(query, (intent, budget, car_type, target_date, 
                               selected_car_id, customer_name, customer_email, 
                               customer_license, checkout_step, history_json, session_id))
    else:
        query = """
            INSERT INTO session_states (session_id, intent, budget, car_type, target_date, 
                                        selected_car_id, customer_name, customer_email, 
                                        customer_license, checkout_step, conversation_history)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (session_id, intent, budget, car_type, target_date, 
                               selected_car_id, customer_name, customer_email, 
                               customer_license, checkout_step, history_json))
        
    conn.commit()
    cursor.close()
    conn.close()

# --- DATABASE BOOKING OPERATIONS ---
def create_pending_booking(session_id, car_id, name, email, license):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO bookings (session_id, car_id, customer_name, customer_email, customer_license, payment_status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
        """, (session_id, car_id, name, email, license))
        conn.commit()
        booking_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return booking_id
    except Exception as e:
        print(f"Error creating pending booking: {e}", file=sys.stderr)
        return None

def execute_payment(session_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Generate random confirmation code
        code = f"BMW-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
        
        cursor.execute("""
            UPDATE bookings 
            SET payment_status = 'paid', confirmation_code = %s
            WHERE session_id = %s AND payment_status = 'pending'
        """, (code, session_id))
        conn.commit()
        
        # Get booking and car details for receipt
        cursor.execute("""
            SELECT b.booking_id, b.confirmation_code, b.customer_name, c.model, c.price, c.source, c.intent
            FROM bookings b
            JOIN car_listings c ON b.car_id = c.id
            WHERE b.session_id = %s
            ORDER BY b.booking_id DESC LIMIT 1
        """, (session_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row
    except Exception as e:
        print(f"Error executing payment: {e}", file=sys.stderr)
        return None

def get_car_by_id(car_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM car_listings WHERE id = %s", (car_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row
    except Exception as e:
        print(f"Error fetching car: {e}", file=sys.stderr)
        return None

# --- MOCK AGENT (Rule-Based Fallback) ---
class MockAgent:
    def process_message(self, session_state, user_message):
        slots = {
            "intent": session_state.get("intent"),
            "budget": session_state.get("budget"),
            "car_type": session_state.get("car_type"),
            "target_date": session_state.get("target_date"),
            "selected_car_id": session_state.get("selected_car_id"),
            "customer_name": session_state.get("customer_name"),
            "customer_email": session_state.get("customer_email"),
            "customer_license": session_state.get("customer_license"),
            "checkout_step": session_state.get("checkout_step") or 'none'
        }
        
        msg = user_message.strip()
        msg_lower = msg.lower()
        
        # Transition 1: Booking request
        book_match = re.search(r'book car id:?\s*(\d+)', msg_lower)
        if book_match:
            slots["selected_car_id"] = int(book_match.group(1))
            slots["checkout_step"] = "form"
            
        # Transition 2: Form submission
        form_match = re.search(r'customer form submitted:\s*name=(.*?),\s*email=(.*?),\s*license=(.*)', msg, re.IGNORECASE)
        if form_match:
            slots["customer_name"] = form_match.group(1).strip()
            slots["customer_email"] = form_match.group(2).strip()
            slots["customer_license"] = form_match.group(3).strip()
            slots["checkout_step"] = "payment"
            # Execute database insert
            create_pending_booking(
                session_state["session_id"],
                slots["selected_car_id"],
                slots["customer_name"],
                slots["customer_email"],
                slots["customer_license"]
            )
            
        # Transition 3: Payment confirmation
        pay_match = re.search(r'payment confirmed:\s*card=(.*)', msg_lower)
        if pay_match:
            slots["checkout_step"] = "confirmed"
            
        # If we are in the checkout flow, process checkout states
        results = []
        if slots["checkout_step"] == "form":
            car = get_car_by_id(slots["selected_car_id"])
            car_name = car["model"] if car else "Selected Car"
            response = f"Let's get your details to book the {car_name}. Please fill out the booking details form."
            component = "checkout_form"
        elif slots["checkout_step"] == "payment":
            car = get_car_by_id(slots["selected_car_id"])
            price_str = f"${car['price']}/mo" if car and car["intent"] == 'rent' else f"${car['price']:,}" if car else ""
            response = f"Please enter your payment details to complete the mock checkout of {price_str}."
            component = "payment_checkout"
        elif slots["checkout_step"] == "confirmed":
            receipt = execute_payment(session_state["session_id"])
            if receipt:
                results = [receipt]
                response = f"Success! Your mock payment has been processed. Confirmation Code: {receipt['confirmation_code']}."
            else:
                response = "Unable to process payment or confirm booking at this time."
            component = "booking_confirmation"
        else:
            # We are in standard matchmaking flow
            # Extract slots from user message
            if not slots["intent"]:
                if "rent" in msg_lower or "lease" in msg_lower or "rental" in msg_lower:
                    slots["intent"] = "rent"
                elif "buy" in msg_lower or "purchase" in msg_lower or "own" in msg_lower:
                    slots["intent"] = "buy"
                    
            numbers = re.findall(r'\$?(\d+[\d,]*\s*k?)', msg_lower)
            for num_str in numbers:
                num_clean = num_str.replace('$', '').replace(',', '').strip()
                val = 0
                if num_clean.endswith('k'):
                    val = int(float(num_clean[:-1]) * 1000)
                else:
                    val = int(num_clean)
                
                if val in [2026, 2027]:
                    continue
                    
                if slots["intent"] == "rent":
                    if val < 10000:
                        slots["budget"] = val
                elif slots["intent"] == "buy":
                    if val > 1000:
                        slots["budget"] = val
                else:
                    slots["budget"] = val
                    
            if not slots["car_type"]:
                if "suv" in msg_lower:
                    slots["car_type"] = "SUV"
                elif "sedan" in msg_lower:
                    slots["car_type"] = "Sedan"
                elif "coupe" in msg_lower:
                    slots["car_type"] = "Coupe"
                elif "convertible" in msg_lower or "roadster" in msg_lower:
                    slots["car_type"] = "Convertible"
                elif "hatchback" in msg_lower:
                    slots["car_type"] = "Hatchback"
                elif "wagon" in msg_lower:
                    slots["car_type"] = "Wagon"
                elif "minivan" in msg_lower:
                    slots["car_type"] = "Minivan"
                elif "pickup" in msg_lower or "truck" in msg_lower:
                    slots["car_type"] = "Pickup"
                elif "hybrid" in msg_lower:
                    slots["car_type"] = "Hybrid"
                elif "electric" in msg_lower or "ev" in msg_lower:
                    slots["car_type"] = "Electric"
                    
            date_matches = re.findall(r'(\d{4}-\d{2}-\d{2})', msg_lower)
            if date_matches:
                slots["target_date"] = date_matches[0]
            else:
                months = {
                    "january": "2026-01-31", "february": "2026-02-28", "march": "2026-03-31",
                    "april": "2026-04-30", "may": "2026-05-31", "june": "2026-06-30",
                    "july": "2026-07-31", "august": "2026-08-31", "september": "2026-09-30",
                    "october": "2026-10-31", "november": "2026-11-30", "december": "2026-12-31",
                    "now": datetime.now().strftime('%Y-%m-%d'), "today": datetime.now().strftime('%Y-%m-%d'),
                    "asap": datetime.now().strftime('%Y-%m-%d')
                }
                for m, dt in months.items():
                    if m in msg_lower:
                        slots["target_date"] = dt
                        break

            # Choose next response step
            if not slots["intent"]:
                response = "Welcome to the AI Car Matchmaker! First, are you looking to rent or buy a vehicle?"
                component = "intent_selector"
            elif slots["budget"] is None:
                if slots["intent"] == "rent":
                    response = "Got it, renting! What is your maximum monthly rental budget in USD? (e.g. $400 - $2,500)"
                else:
                    response = "Got it, buying! What is your maximum purchase budget in USD? (e.g. $25,000 - $140,000+)"
                component = "budget_slider"
            elif not slots["car_type"]:
                response = "Excellent. What category or style do you prefer? (SUV, Sedan, Coupe, Convertible, Hatchback, Wagon, Minivan, Pickup, Hybrid, Electric)"
                component = "car_type_selector"
            elif not slots["target_date"]:
                response = "Understood. When is your target date to have the vehicle by? (Please select a date)"
                component = "date_picker"
            else:
                # All slots filled! Search database
                db_cars = search_cars(slots["intent"], slots["budget"], slots["car_type"], slots["target_date"])
                top_cars = db_cars[:5]
                
                for idx, car in enumerate(top_cars):
                    model_name = car["model"]
                    price_val = car["price"]
                    source_val = car["source"]
                    avail_date = car["availability_date"]
                    brand_val = car["brand"]
                    category_val = car["category"]
                    
                    if slots["intent"] == "rent":
                        explanation = f"Matches your {slots['car_type']} preference, fits comfortably within your ${slots['budget']}/month budget at ${price_val}/mo, and is available from {source_val} by {avail_date}."
                    else:
                        explanation = f"Matches your {slots['car_type']} preference, fits comfortably within your ${slots['budget']:,} purchase budget at ${price_val:,}, and is available from {source_val} by {avail_date}."
                    
                    results.append({
                        "id": car["id"],
                        "model": model_name,
                        "price": price_val,
                        "type": car["type"],
                        "intent": car["intent"],
                        "availability_date": avail_date,
                        "source": source_val,
                        "brand": brand_val,
                        "category": category_val,
                        "explanation": explanation
                    })
                    
                if results:
                    response = f"I've found {len(results)} matching vehicles that fit your profile. Here is your ranked shortlist:"
                else:
                    response = "I couldn't find any vehicles in our listings matching your criteria exactly. Try increasing your budget or extending your target date."
                component = "ranked_results"
                
        return {
            "response": response,
            "component": component,
            "slots": slots,
            "results": results
        }


# --- ANTHROPIC CLAUDE AGENT ---
class AnthropicAgent:
    def __init__(self, api_key):
        import anthropic
        self.client = anthropic.Anthropic(api_key=api_key)
        
    def process_message(self, session_state, user_message):
        system_prompt = """You are an expert car matchmaker assistant for the BMW Challenge.
Your goal is to interview the user to learn 4 slots for matchmaking:
1. intent: rent or buy
2. budget: maximum budget (integer)
3. car_type: SUV, Sedan, Coupe, Convertible, Hatchback, Wagon, Minivan, Pickup, Hybrid, or Electric
4. target_date: availability date limit (format YYYY-MM-DD)

Once matchmaking is complete and user selects a car, you transition to Checkout Mode where you fill checkout details and confirm payment.
Follow these steps:
- Ask only one question at a time.
- If user wants to book a car, trigger selected_car_id slot and transition checkout_step to 'form'.
- Once booking details are provided, execute the create_pending_booking tool, then transition checkout_step to 'payment'.
- Once payment card details are given, execute confirm_payment, then transition checkout_step to 'confirmed'.
- At the end of your response, you MUST output the updated slots in a JSON block enclosed within <slots> and </slots> tags.
Example:
<slots>
{
  "intent": "buy",
  "budget": 60000,
  "car_type": "SUV",
  "target_date": "2026-09-01",
  "selected_car_id": 12,
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_license": "DL-12345",
  "checkout_step": "form"
}
</slots>
"""
        messages = []
        for turn in session_state["history"]:
            messages.append({"role": turn["role"], "content": turn["content"]})
            
        messages.append({"role": "user", "content": user_message})
        
        tools = [
            {
                "name": "search_cars",
                "description": "Searches the database of cars for matching listings when matchmaking slots are filled.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "intent": {"type": "string", "enum": ["rent", "buy"]},
                        "budget": {"type": "integer"},
                        "car_type": {"type": "string"},
                        "target_date": {"type": "string"}
                    },
                    "required": ["intent", "budget"]
                }
            },
            {
                "name": "create_pending_booking",
                "description": "Creates a pending booking record in the database during checkout.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string"},
                        "car_id": {"type": "integer"},
                        "name": {"type": "string"},
                        "email": {"type": "string"},
                        "license": {"type": "string"}
                    },
                    "required": ["session_id", "car_id", "name", "email", "license"]
                }
            },
            {
                "name": "confirm_payment",
                "description": "Updates booking payment status to paid and generates confirmation code.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string"}
                    },
                    "required": ["session_id"]
                }
            }
        ]
        
        current_messages = list(messages)
        tool_results = []
        receipt_data = None
        
        for _ in range(3):
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                system=system_prompt,
                messages=current_messages,
                tools=tools
            )
            
            tool_calls = [block for block in response.content if block.type == "tool_use"]
            if not tool_calls:
                final_text = "".join([block.text for block in response.content if block.type == "text"])
                break
                
            current_messages.append({"role": "assistant", "content": response.content})
            
            for tool_call in tool_calls:
                t_name = tool_call.name
                t_args = tool_call.input
                
                t_content = ""
                if t_name == "search_cars":
                    db_res = search_cars(
                        intent=t_args.get("intent"),
                        budget=t_args.get("budget"),
                        car_type=t_args.get("car_type"),
                        target_date=t_args.get("target_date")
                    )
                    tool_results = db_res[:5]
                    t_content = json.dumps(tool_results)
                elif t_name == "create_pending_booking":
                    booking_id = create_pending_booking(
                        session_id=session_state["session_id"],
                        car_id=t_args.get("car_id"),
                        name=t_args.get("name"),
                        email=t_args.get("email"),
                        license=t_args.get("license")
                    )
                    t_content = json.dumps({"booking_id": booking_id, "status": "pending"})
                elif t_name == "confirm_payment":
                    receipt_data = execute_payment(session_state["session_id"])
                    t_content = json.dumps(receipt_data if receipt_data else {"error": "payment execution failed"})
                
                current_messages.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_call.id,
                            "content": t_content
                        }
                    ]
                })
        
        # Parse slots
        slots = {
            "intent": session_state.get("intent"),
            "budget": session_state.get("budget"),
            "car_type": session_state.get("car_type"),
            "target_date": session_state.get("target_date"),
            "selected_car_id": session_state.get("selected_car_id"),
            "customer_name": session_state.get("customer_name"),
            "customer_email": session_state.get("customer_email"),
            "customer_license": session_state.get("customer_license"),
            "checkout_step": session_state.get("checkout_step") or 'none'
        }
        
        slots_match = re.search(r'<slots>\s*({.*?})\s*</slots>', final_text, re.DOTALL)
        if slots_match:
            try:
                extracted_slots = json.loads(slots_match.group(1))
                for k in slots:
                    if k in extracted_slots and extracted_slots[k] is not None:
                        slots[k] = extracted_slots[k]
            except:
                pass
            response_clean = re.sub(r'<slots>.*?</slots>', '', final_text, flags=re.DOTALL).strip()
        else:
            response_clean = final_text
            
        # Determine UI widget component
        if slots["checkout_step"] == "form":
            component = "checkout_form"
        elif slots["checkout_step"] == "payment":
            component = "payment_checkout"
        elif slots["checkout_step"] == "confirmed":
            component = "booking_confirmation"
        elif not slots["intent"]:
            component = "intent_selector"
        elif slots["budget"] is None:
            component = "budget_slider"
        elif not slots["car_type"]:
            component = "car_type_selector"
        elif not slots["target_date"]:
            component = "date_picker"
        else:
            component = "ranked_results"
            
        # Format results list
        formatted_results = []
        if component == "booking_confirmation" and receipt_data:
            formatted_results = [receipt_data]
        elif component == "ranked_results" and tool_results:
            for car in tool_results:
                model_name = car["model"]
                price_val = car["price"]
                source_val = car["source"]
                avail_date = car["availability_date"]
                brand_val = car["brand"]
                category_val = car["category"]
                
                if slots["intent"] == "rent":
                    explanation = f"Matches your {slots['car_type']} preference, fits comfortably within your ${slots['budget']}/month budget at ${price_val}/mo, and is available from {source_val} by {avail_date}."
                else:
                    explanation = f"Matches your {slots['car_type']} preference, fits comfortably within your ${slots['budget']:,} purchase budget at ${price_val:,}, and is available from {source_val} by {avail_date}."
                
                formatted_results.append({
                    "id": car["id"],
                    "model": model_name,
                    "price": price_val,
                    "type": car["type"],
                    "intent": car["intent"],
                    "availability_date": avail_date,
                    "source": source_val,
                    "brand": brand_val,
                    "category": category_val,
                    "explanation": explanation
                })
        
        return {
            "response": response_clean,
            "component": component,
            "slots": slots,
            "results": formatted_results
        }

def main():
    parser = argparse.ArgumentParser(description="AI Car Matchmaker Agent")
    parser.add_argument("--session_id", type=str, required=True, help="Session Identifier")
    parser.add_argument("--message", type=str, default="", help="User Message")
    args = parser.parse_args()
    
    session_id = args.session_id
    user_msg = args.message
    
    # Load session state
    session_state = load_session(session_id)
    
    # Check for reset message
    if user_msg.lower().strip() in ["/reset", "reset", "clear"]:
        session_state["intent"] = None
        session_state["budget"] = None
        session_state["car_type"] = None
        session_state["target_date"] = None
        session_state["selected_car_id"] = None
        session_state["customer_name"] = None
        session_state["customer_email"] = None
        session_state["customer_license"] = None
        session_state["checkout_step"] = 'none'
        session_state["history"] = []
        user_msg = ""
        
    # Choose Agent Mode
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        agent = AnthropicAgent(api_key)
    else:
        agent = MockAgent()
        
    # Process turn
    result = agent.process_message(session_state, user_msg)
    
    # Update history
    history = session_state["history"]
    if user_msg:
        history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": result["response"]})
    
    # Save session state
    save_session(session_id, result["slots"], history)
    
    # Output JSON response
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
